import pytest
from unittest.mock import MagicMock, patch
from langchain_core.documents import Document

from app.ingestion.chunker import chunk_documents
from app.schemas.rag import SOPChunk, SOPRetrievalResult


def test_chunk_documents():
    docs = [
        Document(
            page_content="Hospital Standard Operating Procedure for Quality Improvement. " * 30,
            metadata={"source": "sop.pdf", "page": 1},
        )
    ]
    chunks = chunk_documents(docs)
    assert len(chunks) >= 1
    assert chunks[0].metadata["source"] == "sop.pdf"


def test_sop_retrieval_schemas():
    chunk = SOPChunk(content="Hand hygiene protocol content", source="SOP-Quality.pdf", page=3)
    result = SOPRetrievalResult(chunks=[chunk], count=1)
    assert result.count == 1
    assert result.chunks[0].page == 3
    assert result.chunks[0].source == "SOP-Quality.pdf"


@patch("app.rag.retriever.get_retriever")
def test_retrieve_documents(mock_get_retriever):
    mock_retriever = MagicMock()
    mock_retriever.invoke.return_value = [
        Document(page_content="Quality protocol test", metadata={"source": "test.pdf", "page": 1})
    ]
    mock_get_retriever.return_value = mock_retriever

    from app.rag.retriever import retrieve_documents
    docs = retrieve_documents("quality protocol")
    assert len(docs) == 1
    assert docs[0].page_content == "Quality protocol test"
