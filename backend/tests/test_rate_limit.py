"""Tests del rate limiting."""
import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")

import pytest
from fastapi.testclient import TestClient

from app import RateLimits, app, get_bot, get_rate_limits, get_settings, get_store
from classes.rate_limit import SlidingWindowLimiter
from classes.storage import ChatStore
from tests.test_api import FakeBot


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def test_allows_up_to_limit_then_blocks():
    clock = FakeClock()
    limiter = SlidingWindowLimiter(limit=3, window_seconds=60, clock=clock)
    assert [limiter.hit("ip") for _ in range(3)] == [None, None, None]
    assert limiter.hit("ip") == pytest.approx(60)  # hay que esperar 60 s


def test_window_slides():
    clock = FakeClock()
    limiter = SlidingWindowLimiter(limit=2, window_seconds=60, clock=clock)
    limiter.hit("ip")
    clock.now += 30
    limiter.hit("ip")
    assert limiter.hit("ip") is not None
    clock.now += 31  # el primer pedido ya salió de la ventana
    assert limiter.hit("ip") is None


def test_limits_are_per_key():
    limiter = SlidingWindowLimiter(limit=1, window_seconds=60, clock=FakeClock())
    assert limiter.hit("ip-a") is None
    assert limiter.hit("ip-b") is None
    assert limiter.hit("ip-a") is not None


@pytest.fixture
def make_client(tmp_path):
    def _make(per_minute: int, daily: int) -> TestClient:
        cfg = get_settings().model_copy(
            update={"rate_limit_per_minute": per_minute, "daily_question_limit": daily}
        )
        store = ChatStore(tmp_path / "test.db")
        limits = RateLimits(cfg)
        app.dependency_overrides[get_store] = lambda: store
        app.dependency_overrides[get_bot] = lambda: FakeBot()
        app.dependency_overrides[get_rate_limits] = lambda: limits
        return TestClient(app)

    yield _make
    app.dependency_overrides.clear()


def ask(client: TestClient, sid: str):
    return client.post("/chat", json={"question": "hola"}, headers={"X-Session-Id": sid})


def test_chat_returns_429_with_retry_after(make_client):
    client = make_client(per_minute=2, daily=100)
    sid = client.post("/session").json()["id"]
    assert ask(client, sid).status_code == 200
    assert ask(client, sid).status_code == 200
    r = ask(client, sid)
    assert r.status_code == 429
    assert int(r.headers["Retry-After"]) > 0


def test_daily_global_limit(make_client):
    client = make_client(per_minute=100, daily=1)
    sid = client.post("/session").json()["id"]
    assert ask(client, sid).status_code == 200
    r = ask(client, sid)
    assert r.status_code == 429
    assert "diario" in r.json()["detail"]
