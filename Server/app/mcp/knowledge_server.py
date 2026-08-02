"""Knowledge MCP Server exposing hospital protocol search and SOP document chunk retrieval capabilities."""

import logging

from mcp.server.mcpserver import MCPServer

from app.rag.retriever import retrieve_documents
from app.schemas.rag import SOPChunk
from app.schemas.rag import SOPRetrievalResult

logger = logging.getLogger(__name__)

knowledge_mcp_server = MCPServer("Knowledge MCP Server")


@knowledge_mcp_server.tool()
def search_hospital_protocol(query: str) -> dict:
    """Search hospital SOP protocols for a given query and return matching protocol content."""
    documents = retrieve_documents(query)
    chunks = [
        SOPChunk(
            content=doc.page_content,
            source=doc.metadata.get("source", "unknown"),
            page=doc.metadata.get("page"),
        )
        for doc in documents
    ]
    return SOPRetrievalResult(chunks=chunks, count=len(chunks)).model_dump(mode="json")


@knowledge_mcp_server.tool()
def retrieve_relevant_chunks(query: str) -> dict:
    """Retrieve relevant document chunks from ChromaDB vector store matching the query string."""
    documents = retrieve_documents(query)
    chunks = [
        {
            "content": doc.page_content,
            "source": doc.metadata.get("source", "unknown"),
            "page": doc.metadata.get("page"),
        }
        for doc in documents
    ]
    return {"chunks": chunks, "count": len(chunks)}
