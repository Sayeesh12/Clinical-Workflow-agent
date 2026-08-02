from langchain_core.tools import tool

from app.mcp.client import mcp_client


@tool
def retrieve_hospital_sop(question: str) -> dict:
    """Search hospital SOP documents and return relevant document chunks."""
    return mcp_client.call_tool("knowledge", "search_hospital_protocol", {"query": question})
