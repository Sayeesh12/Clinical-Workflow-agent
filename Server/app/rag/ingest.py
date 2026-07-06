import logging
import time

from langchain_chroma import Chroma

from app.core.config import settings
from app.core.embeddings import embeddings
from app.rag.loader import load_pdfs_from_directory
from app.rag.splitter import text_splitter

logger = logging.getLogger(__name__)


def _is_rate_limit_error(exc: Exception) -> bool:
    message = str(exc)
    return "429" in message or "RESOURCE_EXHAUSTED" in message


def _add_batch_with_retry(
    vector_store: Chroma,
    batch: list,
    max_retries: int = 5,
) -> None:
    for attempt in range(max_retries):
        try:
            vector_store.add_documents(batch)
            return
        except Exception as exc:
            if not _is_rate_limit_error(exc) or attempt == max_retries - 1:
                raise

            wait_seconds = settings.embed_ingest_retry_seconds * (attempt + 1)
            logger.warning(
                "Embedding rate limit hit. Retrying in %ds (attempt %d/%d).",
                wait_seconds,
                attempt + 1,
                max_retries,
            )
            time.sleep(wait_seconds)


def ingest_sop_documents() -> None:
    documents = load_pdfs_from_directory(settings.sop_documents_path)
    if not documents:
        logger.warning("No SOP documents found in %s", settings.sop_documents_path)
        return

    chunks = text_splitter.split_documents(documents)
    vector_store = Chroma(
        persist_directory=settings.chroma_persist_directory,
        embedding_function=embeddings,
    )

    batch_size = settings.embed_ingest_batch_size
    total_batches = (len(chunks) + batch_size - 1) // batch_size

    for index in range(0, len(chunks), batch_size):
        batch = chunks[index : index + batch_size]
        batch_number = (index // batch_size) + 1
        logger.info(
            "Embedding batch %d/%d (%d chunks)",
            batch_number,
            total_batches,
            len(batch),
        )
        _add_batch_with_retry(vector_store, batch)

        if index + batch_size < len(chunks):
            time.sleep(settings.embed_ingest_delay_seconds)

    logger.info("Indexed %d chunks into ChromaDB", len(chunks))


if __name__ == "__main__":
    from app.core.logging import setup_logging

    setup_logging()
    ingest_sop_documents()
