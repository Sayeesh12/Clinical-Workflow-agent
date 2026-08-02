"""Embedder module to generate embeddings and store chunked documents into ChromaDB."""

import logging
import time
from typing import List

from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.core.config import settings
from app.core.embeddings import embeddings

logger = logging.getLogger(__name__)


def _is_rate_limit_error(exc: Exception) -> bool:
    message = str(exc)
    return "429" in message or "RESOURCE_EXHAUSTED" in message


def _add_batch_with_retry(
    vector_store: Chroma,
    batch: List[Document],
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


def embed_and_store_chunks(chunks: List[Document]) -> int:
    """Generate embeddings for document chunks and store them into ChromaDB.

    Args:
        chunks: List of chunked Document objects.

    Returns:
        int: Number of chunks embedded and indexed into ChromaDB.
    """
    if not chunks:
        logger.warning("No chunks provided to embed_and_store_chunks.")
        return 0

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

    logger.info("Successfully indexed %d chunks into ChromaDB at '%s'", len(chunks), settings.chroma_persist_directory)
    return len(chunks)
