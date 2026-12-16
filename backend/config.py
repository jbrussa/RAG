"""Configuración central de la aplicación.

Todos los valores "ajustables" (modelos, rutas, límites) viven acá y se pueden
sobrescribir con variables de entorno o con el archivo .env, sin tocar código.
"""
from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# Carpeta donde está este archivo (backend/). Así las rutas no dependen
# de desde dónde se ejecute el comando.
BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    # --- OpenAI ---
    openai_api_key: SecretStr  # obligatorio: si falta, la app no arranca
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.2
    # IMPORTANTE: el modelo de embeddings tiene que ser el mismo al indexar
    # (ingest.py) y al consultar. Si lo cambiás, volvé a correr ingest.py.
    embedding_model: str = "text-embedding-3-small"

    # --- Rutas ---
    docs_dir: Path = BASE_DIR / "docs"
    data_dir: Path = BASE_DIR / "db"
    collection_name: str = "docs"

    # --- Ingesta (cómo se parten los documentos) ---
    chunk_size: int = 1000
    chunk_overlap: int = 150

    # --- Sobre la base de conocimiento ---
    # Se usan al reformular la pregunta: de qué tratan los documentos y en qué
    # idioma están (la búsqueda se escribe en ese idioma).
    kb_subject: str = "Pyplan, a corporate planning and analytics platform"
    docs_language: str = "English"

    # --- Recuperación ---
    retrieval_k: int = 4
    # Relevancia mínima (0 a 1) para que un chunk se use como contexto.
    min_relevance: float = 0.3

    # --- Conversación ---
    history_messages: int = 6  # últimos N mensajes que ve el modelo (3 turnos)
    session_timeout_minutes: int = 15
    max_question_chars: int = 1000

    # --- Protección de costos (rate limiting) ---
    questions_per_ip_per_day: int = 10  # preguntas por IP cada 24 horas
    daily_question_limit: int = 300  # preguntas por día entre TODOS los usuarios
    # Cuántos proxies de confianza hay delante de la app (Render = 1).
    # 0 = ignorar X-Forwarded-For (desarrollo local: no hay proxy y el header
    # lo podría inventar cualquiera). Ver client_ip() en app.py.
    trusted_proxy_hops: int = 0

    # --- API ---
    cors_origins: list[str] = ["http://localhost:3000"]

    @property
    def chroma_dir(self) -> Path:
        return self.data_dir / "chroma"

    @property
    def sqlite_path(self) -> Path:
        return self.data_dir / "base.db"


@lru_cache
def get_settings() -> Settings:
    """Devuelve una única instancia de Settings (se lee el .env una sola vez)."""
    return Settings()
