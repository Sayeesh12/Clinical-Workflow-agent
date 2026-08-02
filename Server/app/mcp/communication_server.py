"""Communication MCP Server exposing email delivery capabilities."""

import logging

from mcp.server.mcpserver import MCPServer

from app.services.gmail_service import gmail_service

logger = logging.getLogger(__name__)

communication_mcp_server = MCPServer("Communication MCP Server")


@communication_mcp_server.tool()
def send_email(recipient: str, subject: str, body: str) -> dict:
    """Send an email to a recipient with subject and body content."""
    result = gmail_service.send_email(recipient, subject, body)
    return result.model_dump(mode="json")

