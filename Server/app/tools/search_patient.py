from langchain_core.tools import tool

from app.mcp.client import mcp_client


@tool
def search_patient(name: str) -> dict:
    """Search patients by name. Returns structured patient records."""
    return mcp_client.call_tool("patient", "search_patient", {"name": name})
