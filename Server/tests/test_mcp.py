import pytest
from app.mcp.patient_server import patient_mcp_server
from app.mcp.communication_server import communication_mcp_server
from app.mcp.knowledge_server import knowledge_mcp_server
from app.mcp.client import mcp_client


def test_mcp_servers_registered():
    assert patient_mcp_server.name == "Patient MCP Server"
    assert communication_mcp_server.name == "Communication MCP Server"
    assert knowledge_mcp_server.name == "Knowledge MCP Server"


def test_invalid_mcp_server_raises_error():
    with pytest.raises(ValueError, match="Unknown MCP Server"):
        mcp_client.call_tool("nonexistent_server", "dummy_tool", {})
