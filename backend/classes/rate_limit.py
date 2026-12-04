"""Rate limiting en memoria con ventana deslizante.

Idea: por cada clave (por ejemplo, una IP) guardamos los momentos de sus
últimos pedidos. Si dentro de la ventana (ej. 60 s) ya hay `limit` pedidos,
el siguiente se rechaza.

Limitación: vive en la memoria del proceso. Sirve con una sola instancia del
servidor (nuestro caso en Render). Con varias instancias habría que guardar
los contadores en un lugar compartido, por ejemplo Redis.
"""
import threading
import time
from collections import defaultdict, deque
from typing import Callable


class SlidingWindowLimiter:
    def __init__(self, limit: int, window_seconds: float, clock: Callable[[], float] = time.monotonic):
        self.limit = limit
        self.window = window_seconds
        self.clock = clock  # inyectable para poder testear sin esperar de verdad
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        # Los endpoints `def` corren en varios hilos a la vez: el lock evita que
        # dos pedidos simultáneos lean/escriban el mismo contador al mismo tiempo.
        self._lock = threading.Lock()

    def hit(self, key: str) -> float | None:
        """Registra un pedido de `key`.

        Devuelve None si está permitido, o los segundos que hay que esperar si
        se superó el límite (el pedido rechazado no se cuenta).
        """
        now = self.clock()
        with self._lock:
            hits = self._hits[key]
            # Descartar los pedidos que ya salieron de la ventana
            while hits and now - hits[0] >= self.window:
                hits.popleft()
            if len(hits) >= self.limit:
                return self.window - (now - hits[0])
            hits.append(now)
            return None
