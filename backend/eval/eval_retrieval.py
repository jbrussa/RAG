"""Evaluación de la RECUPERACIÓN del RAG (sin generar respuestas).

Para cada pregunta del set mide:
  - si la búsqueda trajo al menos un documento esperado ("acierto")
  - para preguntas fuera de tema (expected = []), que NO traiga nada

Uso (desde backend/):  python -m eval.eval_retrieval
Costo: solo embeddings + el paso de reformulación (fracciones de centavo).
"""
import json
import sys
import warnings
from pathlib import Path

from classes.rag import RAGBot
from config import get_settings

warnings.filterwarnings("ignore")
CASES = Path(__file__).parent / "retrieval_cases.json"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # acentos bien en la consola de Windows
    bot = RAGBot(get_settings())
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    hits = 0
    for case in cases:
        history = [tuple(m) for m in case.get("history", [])]
        query = bot.search_query(case["question"], history)
        docs = bot.retrieve(query)
        found = {d.metadata["source"] for d, _ in docs}
        expected = set(case["expected"])
        ok = (not found) if not expected else bool(found & expected)
        hits += ok
        top = max((s for _, s in docs), default=None)
        print(f"{'OK ' if ok else 'MAL'} {case['question']}")
        print(f"     búsqueda: {query}")
        print(f"     encontró: {sorted(found) or '-'}  (mejor relevancia: {top:.2f})" if top is not None
              else "     encontró: -")
    print(f"\nAciertos: {hits}/{len(cases)} ({hits / len(cases):.0%})")


if __name__ == "__main__":
    main()
