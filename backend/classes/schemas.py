"""Modelos de entrada y salida de la API (validados automáticamente por FastAPI)."""
from pydantic import BaseModel, Field


class SessionResponse(BaseModel):
    id: str


class ChatRequest(BaseModel):
    # min/max length: rechazamos preguntas vacías o enormes ANTES de gastar
    # tokens en OpenAI. (El máximo real se valida también en app.py con Settings.)
    question: str = Field(min_length=1, max_length=4000)


class SourceOut(BaseModel):
    source: str
    title: str
    relevance: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceOut]
