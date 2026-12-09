"""Tests de la lógica propia de RAGBot, con un modelo falso (sin OpenAI)."""
import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from langchain_core.messages import AIMessage

from classes.rag import RAGBot
from config import get_settings


class FakeLLM:
    def __init__(self, reply: str):
        self.reply = reply
        self.received = None

    def invoke(self, messages):
        self.received = messages
        return AIMessage(self.reply)


def make_bot(reply: str) -> RAGBot:
    # Creamos el bot sin __init__ para no conectar con OpenAI ni con Chroma
    bot = RAGBot.__new__(RAGBot)
    bot.settings = get_settings()
    bot.rewriter = FakeLLM(reply)
    return bot


def test_search_query_uses_rewriter_output():
    bot = make_bot('"Does Pyplan help with sales planning?"')
    assert bot.search_query("¿y para ventas?", []) == "Does Pyplan help with sales planning?"


def test_search_query_falls_back_to_question_if_empty():
    bot = make_bot("   ")
    assert bot.search_query("¿Qué es Pyplan?", []) == "¿Qué es Pyplan?"


def test_search_query_sends_docs_language_and_truncated_history():
    bot = make_bot("query")
    long_answer = "x" * 1000
    bot.search_query("¿y eso?", [("user", "hola"), ("assistant", long_answer)])
    system, human = bot.rewriter.received
    assert bot.settings.docs_language in system.content
    assert "x" * 300 in human.content and "x" * 301 not in human.content
