import logging
from pathlib import Path

from langchain_core.documents import Document
from pypdf import PdfReader

logger = logging.getLogger(__name__)


def load_pdf(file_path: str | Path) -> list[Document]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    reader = PdfReader(str(path))
    documents = [
        Document(
            page_content=page.extract_text() or "",
            metadata={"source": path.name, "page": page_number},
        )
        for page_number, page in enumerate(reader.pages)
    ]
    logger.info("Loaded %d pages from %s", len(documents), path.name)
    return documents


def load_pdfs_from_directory(directory: str | Path) -> list[Document]:
    path = Path(directory)
    if not path.exists():
        raise FileNotFoundError(f"Directory not found: {path}")

    documents: list[Document] = []
    for pdf_path in sorted(path.glob("*.pdf")):
        documents.extend(load_pdf(pdf_path))

    logger.info("Loaded %d total pages from %s", len(documents), path)
    return documents
