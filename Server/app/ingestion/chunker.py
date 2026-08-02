"""Document chunker module for splitting parsed documents into optimal text chunks."""

import logging
import sys
from typing import List

# Bypass optional spacy module import issues on Python 3.14
sys.modules["spacy"] = None

from langchain_core.documents import Document
from langchain_text_splitters.character import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)

default_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
)


def chunk_documents(
    documents: List[Document],
    splitter: RecursiveCharacterTextSplitter = default_splitter,
) -> List[Document]:
    """Split a list of Document objects into text chunks.

    Args:
        documents: List of input Document objects.
        splitter: Text splitter instance to use.

    Returns:
        List[Document]: List of chunked Document objects.
    """
    if not documents:
        return []

    chunks = splitter.split_documents(documents)
    logger.info("Split %d document pages into %d chunks", len(documents), len(chunks))
    return chunks
