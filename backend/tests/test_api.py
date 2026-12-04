"""Tests de la API con un bot falso: no llaman a OpenAI, son rápidos y gratis."""
import os
from datetime import datetime, timedelta

os.environ.setdefault("OPENAI_API_KEY", "test-key")  # antes de importar la app

import pytest
from fastapi.testclient import TestClient

from app import RateLimits, app, get_bot, get_rate_limits, get_settings, get_store
from classes.rag import RAGAnswer, Source
from classes.storage import ChatStore


class FakeBot:
    """Imita a RAGBot y recuerda con qué historial lo llamaron."""

    def __init__(self):
        self.calls = []

    def answer(self, question, history):
        self.calls.append((question, history))
        return RAGAnswer(
            answer=f"respuesta a: {question}",
            sources=[Source(source="home.md", title="Home", relevance=0.9)],
            search_query=question,
        )


@pytest.fixture
def store(tmp_path):
    return ChatStore(tmp_path / "test.db")


@pytest.fixture
def bot():
    return FakeBot()


@pytest.fixture
def client(store, bot):
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_bot] = lambda: bot
    # Limitador nuevo y generoso por test: que el rate limit no interfiera acá
    limits = RateLimits(get_settings().model_copy(update={"questions_per_ip_per_day": 1000}))
    app.dependency_overrides[get_rate_limits] = lambda: limits
    yield TestClient(app)
    app.dependency_overrides.clear()


def new_session(client) -> str:
    return client.post("/session").json()["id"]


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_chat_returns_answer_and_sources(client):
    sid = new_session(client)
    r = client.post("/chat", json={"question": "Qué es Pyplan?"}, headers={"X-Session-Id": sid})
    assert r.status_code == 200
    assert r.json() == {
        "answer": "respuesta a: Qué es Pyplan?",
        "sources": [{"source": "home.md", "title": "Home", "relevance": 0.9}],
    }


def test_history_is_passed_to_bot(client, bot):
    sid = new_session(client)
    headers = {"X-Session-Id": sid}
    client.post("/chat", json={"question": "primera"}, headers=headers)
    client.post("/chat", json={"question": "segunda"}, headers=headers)
    assert bot.calls[0][1] == []
    assert bot.calls[1][1] == [("user", "primera"), ("assistant", "respuesta a: primera")]


def test_missing_session_header(client):
    assert client.post("/chat", json={"question": "hola"}).status_code == 401


def test_unknown_session(client):
    r = client.post("/chat", json={"question": "hola"}, headers={"X-Session-Id": "no-existe"})
    assert r.status_code == 401


@pytest.mark.parametrize("question", ["", "   ", "x" * 5000])
def test_invalid_question_is_rejected_without_calling_llm(client, bot, question):
    sid = new_session(client)
    r = client.post("/chat", json={"question": question}, headers={"X-Session-Id": sid})
    assert r.status_code == 422
    assert bot.calls == []


def test_session_expires_after_inactivity(store):
    store.create_session("s1", "1.1.1.1")
    assert not store.is_expired("s1", timedelta(minutes=15))
    # Simulamos que pasaron 20 minutos
    with store._connect() as conn:
        old = (datetime.now() - timedelta(minutes=20)).isoformat()
        conn.execute("UPDATE sesiones SET fecha = ? WHERE id = 's1'", (old,))
    assert store.is_expired("s1", timedelta(minutes=15))


def test_activity_renews_session(store):
    store.create_session("s1", "1.1.1.1")
    with store._connect() as conn:
        old = (datetime.now() - timedelta(minutes=20)).isoformat()
        conn.execute("UPDATE sesiones SET fecha = ? WHERE id = 's1'", (old,))
    now = datetime.now()
    store.add_exchange("s1", "hola", "chau", now, now)
    assert not store.is_expired("s1", timedelta(minutes=15))


def test_recent_history_is_limited_and_ordered(store):
    now = datetime.now()
    for i in range(5):
        store.add_exchange("s1", f"q{i}", f"a{i}", now, now)
    assert store.recent_history("s1", limit=4) == [
        ("user", "q3"), ("assistant", "a3"), ("user", "q4"), ("assistant", "a4"),
    ]
