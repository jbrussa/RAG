"""Indexa los documentos Markdown de docs/ en la base vectorial (Chroma).

Uso:  python ingest.py

Es idempotente: cada ejecución borra la colección y la vuelve a crear, así
correrlo dos veces no duplica los chunks.
"""
import logging

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from classes.rag import RAGBot
from config import Settings, get_settings

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("ingest")


def load_documents(settings: Settings) -> list[Document]:
    documents = []
    for path in sorted(settings.docs_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        # Los docs empiezan con "Title: ...": lo guardamos como metadata para
        # mostrar fuentes legibles en el frontend.
        first_line = text.splitlines()[0] if text else ""
        title = first_line.removeprefix("Title:").strip() if first_line.startswith("Title:") else path.stem
        documents.append(Document(page_content=text, metadata={"source": path.name, "title": title}))
    return documents


def split_documents(documents: list[Document], settings: Settings) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    return splitter.split_documents(documents)


def main() -> None:
    settings = get_settings()
    documents = load_documents(settings)
    if not documents:
        log.error("No se encontraron archivos .md en %s", settings.docs_dir)
        return

    chunks = split_documents(documents, settings)
    # IDs determinísticos: archivo + posición. Facilita depurar qué chunk se usó.
    ids = []
    counters: dict[str, int] = {}
    for chunk in chunks:
        source = chunk.metadata["source"]
        counters[source] = counters.get(source, 0) + 1
        ids.append(f"{source}#{counters[source]}")

    log.info("%d documentos -> %d chunks", len(documents), len(chunks))

    vectorstore = RAGBot(settings).vectorstore
    vectorstore.reset_collection()  # borrar lo anterior: evita duplicados
    vectorstore.add_documents(chunks, ids=ids)
    log.info("Colección '%s' actualizada en %s", settings.collection_name, settings.chroma_dir)


if __name__ == "__main__":
    main()
