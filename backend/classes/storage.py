"""Persistencia de sesiones e historial de chat en SQLite.

Esta capa solo guarda y lee datos: no sabe nada de HTTP ni de FastAPI.
Quien la usa (app.py) decide qué hacer si una sesión no existe o venció.
"""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path


class ChatStore:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        # Crear la carpeta si no existe (antes la app fallaba si faltaba db/)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._create_tables()

    @contextmanager
    def _connect(self):
        # Nota: `with sqlite3.connect(...)` hace commit pero NO cierra la
        # conexión; por eso la cerramos explícitamente.
        conn = sqlite3.connect(self.db_path)
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _create_tables(self) -> None:
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sesiones (
                    id TEXT NOT NULL,
                    ip TEXT NOT NULL,
                    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS historial (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    idsession TEXT NOT NULL,
                    rol TEXT NOT NULL,
                    mensaje TEXT NOT NULL,
                    fecha_hora DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Índice para que buscar el historial de una sesión sea rápido
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_historial_session ON historial(idsession)"
            )

    # --- Sesiones ---

    def create_session(self, session_id: str, ip: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO sesiones (id, ip, fecha) VALUES (?, ?, ?)",
                (session_id, ip, datetime.now().isoformat()),
            )

    def last_activity(self, session_id: str) -> datetime | None:
        """Última vez que la sesión se usó (creación o último mensaje).

        Devuelve None si la sesión no existe.
        """
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT MAX(s.fecha, COALESCE(MAX(h.fecha_hora), s.fecha))
                FROM sesiones s
                LEFT JOIN historial h ON h.idsession = s.id
                WHERE s.id = ?
                GROUP BY s.id
                """,
                (session_id,),
            ).fetchone()
        return datetime.fromisoformat(row[0]) if row else None

    def is_expired(self, session_id: str, timeout: timedelta) -> bool:
        last = self.last_activity(session_id)
        return last is None or datetime.now() - last > timeout

    # --- Historial ---

    def add_exchange(
        self,
        session_id: str,
        question: str,
        answer: str,
        asked_at: datetime,
        answered_at: datetime,
    ) -> None:
        with self._connect() as conn:
            conn.executemany(
                "INSERT INTO historial (idsession, rol, mensaje, fecha_hora) VALUES (?, ?, ?, ?)",
                [
                    (session_id, "user", question, asked_at.isoformat()),
                    (session_id, "assistant", answer, answered_at.isoformat()),
                ],
            )

    def recent_history(self, session_id: str, limit: int) -> list[tuple[str, str]]:
        """Últimos `limit` mensajes como (rol, mensaje), del más viejo al más nuevo."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT rol, mensaje FROM historial
                WHERE idsession = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        return list(reversed(rows))
