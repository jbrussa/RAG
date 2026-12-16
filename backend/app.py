"""API del chatbot RAG.

Ejecutar en desarrollo:  fastapi dev app.py
Documentación interactiva: http://127.0.0.1:8000/docs
"""
import logging
import time
import uuid
from datetime import datetime, timedelta
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from classes.rag import RAGBot
from classes.rate_limit import SlidingWindowLimiter
from classes.schemas import ChatRequest, ChatResponse, SessionResponse, SourceOut
from classes.storage import ChatStore
from config import Settings, get_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("ragsite")

settings = get_settings()

app = FastAPI(title="RAG Site API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Session-Id"],
)


# --- Dependencias ---
# FastAPI las "inyecta" en cada endpoint. Al estar cacheadas, se crean una sola
# vez. Y en los tests se pueden reemplazar por versiones falsas (sin OpenAI).

@lru_cache
def get_store() -> ChatStore:
    return ChatStore(get_settings().sqlite_path)


@lru_cache
def get_bot() -> RAGBot:
    return RAGBot(get_settings())


class RateLimits:
    def __init__(self, cfg: Settings):
        self.per_ip = SlidingWindowLimiter(cfg.questions_per_ip_per_day, window_seconds=24 * 3600)
        self.daily = SlidingWindowLimiter(cfg.daily_question_limit, window_seconds=24 * 3600)


@lru_cache
def get_rate_limits() -> RateLimits:
    return RateLimits(get_settings())


def client_ip(request: Request, trusted_hops: int | None = None) -> str:
    """IP real del visitante, a prueba de IPs inventadas.

    Detrás de un proxy (Render), la conexión viene del proxy y la IP del
    visitante llega en X-Forwarded-For. Ese header lo puede escribir cualquiera:
    el proxy NO lo borra, solo AGREGA al final la IP que ve. Por ejemplo:

        X-Forwarded-For: 6.6.6.6 (inventada por el cliente), 181.1.2.3 (agregada por Render)

    Por eso se cuenta desde la DERECHA tantos lugares como proxies de confianza
    haya (trusted_proxy_hops). Tomar el primer valor sería un agujero de seguridad.
    """
    hops = get_settings().trusted_proxy_hops if trusted_hops is None else trusted_hops
    forwarded = request.headers.get("x-forwarded-for")
    if hops > 0 and forwarded:
        hosts = [h.strip() for h in forwarded.split(",") if h.strip()]
        if len(hosts) >= hops:
            return hosts[-hops]
    return request.client.host if request.client else "unknown"


def enforce_rate_limit(request: Request, limits: Annotated[RateLimits, Depends(get_rate_limits)]) -> None:
    """Se ejecuta ANTES del endpoint: si se supera un límite, corta con 429."""
    ip = client_ip(request)
    wait = limits.per_ip.hit(ip)
    if wait is not None:
        log.warning("rate limit por IP superado ip=%s", ip)
        raise HTTPException(
            status_code=429,
            detail="Alcanzaste el límite de preguntas de la demo por hoy. Volvé a intentar más tarde.",
            headers={"Retry-After": str(int(wait) + 1)},
        )
    if limits.daily.hit("global") is not None:
        log.warning("límite diario global alcanzado")
        raise HTTPException(
            status_code=429,
            detail="La demo alcanzó su límite de uso diario. Volvé a intentar mañana.",
        )


StoreDep = Annotated[ChatStore, Depends(get_store)]
BotDep = Annotated[RAGBot, Depends(get_bot)]
SettingsDep = Annotated[Settings, Depends(get_settings)]


# --- Endpoints ---

@app.get("/health")
def health() -> dict[str, str]:
    """Para que el servicio de hosting sepa que la API está viva."""
    return {"status": "ok"}


@app.post("/session")
def create_session(request: Request, store: StoreDep) -> SessionResponse:
    session_id = str(uuid.uuid4())
    store.create_session(session_id, client_ip(request))
    return SessionResponse(id=session_id)


# Nota: los endpoints son `def` y no `async def` a propósito. Las llamadas a
# OpenAI y SQLite de acá son bloqueantes; con `def`, FastAPI las corre en un
# hilo aparte y el servidor puede seguir atendiendo otras requests.
@app.post("/chat", dependencies=[Depends(enforce_rate_limit)])
def chat(
    body: ChatRequest,
    store: StoreDep,
    bot: BotDep,
    cfg: SettingsDep,
    x_session_id: Annotated[str | None, Header()] = None,
) -> ChatResponse:
    if not x_session_id:
        raise HTTPException(status_code=401, detail="Falta el header X-Session-Id")
    if store.is_expired(x_session_id, timedelta(minutes=cfg.session_timeout_minutes)):
        raise HTTPException(status_code=401, detail="La sesión no existe o venció")

    question = body.question.strip()
    if not question or len(question) > cfg.max_question_chars:
        raise HTTPException(
            status_code=422,
            detail=f"La pregunta debe tener entre 1 y {cfg.max_question_chars} caracteres",
        )

    history = store.recent_history(x_session_id, cfg.history_messages)
    asked_at = datetime.now()
    start = time.perf_counter()
    try:
        result = bot.answer(question, history)
    except Exception:
        # Logueamos el detalle para nosotros, pero al usuario no le mostramos
        # errores internos (podrían filtrar información sensible).
        log.exception("Error generando la respuesta")
        raise HTTPException(status_code=502, detail="No se pudo generar la respuesta. Probá de nuevo.")

    # Observabilidad: qué se buscó, cuánto tardó y qué fuentes se usaron.
    log.info(
        "chat session=%s latency=%.2fs search_query=%r sources=%s",
        x_session_id[:8],
        time.perf_counter() - start,
        result.search_query,
        [s.source for s in result.sources],
    )

    store.add_exchange(x_session_id, question, result.answer, asked_at, datetime.now())
    return ChatResponse(
        answer=result.answer,
        sources=[SourceOut(**vars(s)) for s in result.sources],
    )
