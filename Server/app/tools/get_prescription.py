from langchain_core.tools import tool

from app.mcp.client import mcp_client


@tool
def get_prescription(patient_id: int) -> dict:
    """Retrieve the latest prescription for a patient."""
    return mcp_client.call_tool("patient", "get_prescription", {"patient_id": patient_id})
