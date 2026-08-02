"""Automated Document Ingestion Pipeline Orchestrator.

Orchestrates:
Download PDF from S3 -> Parse PDF -> Chunk -> Generate Embeddings -> Store into ChromaDB.
"""

import logging
from pathlib import Path
from typing import Optional

from app.core.config import settings
from app.ingestion.chunker import chunk_documents
from app.ingestion.embedder import embed_and_store_chunks
from app.ingestion.parser import parse_pdf, parse_pdfs_from_directory
from app.services.s3_service import s3_service

logger = logging.getLogger(__name__)


def run_ingestion_pipeline(file_key: Optional[str] = None) -> int:
    """Execute offline document ingestion pipeline.

    Args:
        file_key: Optional specific S3 object key to ingest. If None, ingests all S3 PDFs.

    Returns:
        int: Total number of chunks embedded into ChromaDB.
    """
    logger.info("Starting document ingestion pipeline...")
    staging_dir = Path(settings.sop_documents_path)
    staging_dir.mkdir(parents=True, exist_ok=True)

    if file_key:
        logger.info("Ingesting single file key from S3: '%s'", file_key)
        target_local_path = staging_dir / Path(file_key).name
        if not s3_service.download_document(file_key, str(target_local_path)):
            logger.error("Failed to download file '%s' from S3 for ingestion.", file_key)
            return 0
        documents = parse_pdf(target_local_path)
    else:
        logger.info("Downloading all SOP PDFs from S3 bucket '%s'", settings.s3_bucket_name)
        downloaded_paths = s3_service.download_all_documents(str(staging_dir))
        logger.info("Downloaded %d PDF files from S3 to '%s'", len(downloaded_paths), staging_dir)
        documents = parse_pdfs_from_directory(staging_dir)

    if not documents:
        logger.warning("No documents parsed during ingestion pipeline.")
        return 0

    # Chunk parsed document pages
    chunks = chunk_documents(documents)

    # Embed and store into ChromaDB
    indexed_count = embed_and_store_chunks(chunks)
    logger.info("Ingestion pipeline completed successfully. Total indexed chunks: %d", indexed_count)
    return indexed_count


if __name__ == "__main__":
    from app.core.logging import setup_logging

    setup_logging()
    run_ingestion_pipeline()
