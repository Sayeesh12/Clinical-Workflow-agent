from langchain_core.tools import tool

from app.rag.retriever import retrieve_documents
from app.schemas.rag import SOPChunk
from app.schemas.rag import SOPRetrievalResult


@tool
def retrieve_hospital_sop(question: str) -> dict:
    """Search hospital SOP documents and return relevant document chunks."""
    documents = retrieve_documents(question)
    chunks = [
        SOPChunk(
            content=doc.page_content,
            source=doc.metadata.get("source", "unknown"),
            page=doc.metadata.get("page"),
        )
        for doc in documents
    ]
    return SOPRetrievalResult(chunks=chunks, count=len(chunks)).model_dump(mode="json")
