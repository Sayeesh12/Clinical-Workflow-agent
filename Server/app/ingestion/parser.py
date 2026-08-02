"""PDF parser module for extracting documents from PDF files."""

import logging
from pathlib import Path
from typing import List, Union

from langchain_core.documents import Document
from pypdf import PdfReader

logger = logging.getLogger(__name__)


def parse_pdf(file_path: Union[str, Path]) -> List[Document]:
    """Parse a single PDF file and extract page contents into Document objects.

    Args:
        file_path: Path to the PDF file to parse.

    Returns:
        List[Document]: List of LangChain Document objects.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")

    reader = PdfReader(str(path))
    documents = [
        Document(
            page_content=page.extract_text() or "",
            metadata={"source": path.name, "page": page_number + 1},
        )
        for page_number, page in enumerate(reader.pages)
    ]
    logger.info("Parsed %d pages from %s", len(documents), path.name)
    return documents


def parse_pdfs_from_directory(directory: Union[str, Path]) -> List[Document]:
    """Parse all PDF files in a given directory into Document objects.

    Args:
        directory: Local directory containing PDF files.

    Returns:
        List[Document]: Combined list of Document objects.
    """
    path = Path(directory)
    if not path.exists():
        logger.warning("Directory not found for PDF parsing: %s", path)
        return []

    documents: List[Document] = []
    pdf_files = sorted(path.glob("*.pdf"))
    for pdf_path in pdf_files:
        try:
            documents.extend(parse_pdf(pdf_path))
        except Exception as e:
            logger.error("Failed to parse PDF '%s': %s", pdf_path, e)

    logger.info("Parsed %d total pages from %d PDFs in %s", len(documents), len(pdf_files), path)
    return documents
