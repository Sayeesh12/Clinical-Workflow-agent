import logging

from langchain_core.documents import Document

from app.rag.vector_store import get_vector_store

logger = logging.getLogger(__name__)

_retriever = None


def get_retriever():
    global _retriever
    if _retriever is None:
        vector_store = get_vector_store()
        _retriever = vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 3},
        )
    return _retriever


def retrieve_documents(query: str) -> list[Document]:
    retriever = get_retriever()
    documents = retriever.invoke(query)
    logger.info("Retrieved %d chunks for query", len(documents))
    return documents
