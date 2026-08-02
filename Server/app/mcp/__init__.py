"""Model Context Protocol (MCP) package containing MCP Servers and MCP Client."""

from app.mcp.client import mcp_client
from app.mcp.communication_server import communication_mcp_server
from app.mcp.knowledge_server import knowledge_mcp_server
from app.mcp.patient_server import patient_mcp_server

__all__ = [
    "mcp_client",
    "patient_mcp_server",
    "knowledge_mcp_server",
    "communication_mcp_server",
]
