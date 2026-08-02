"""MCP Client Manager for routing tool calls from LangGraph agent to appropriate MCP Servers."""

import asyncio
import json
import logging
from typing import Any, Dict

from mcp.server.mcpserver import MCPServer

from app.mcp.communication_server import communication_mcp_server
from app.mcp.knowledge_server import knowledge_mcp_server
from app.mcp.patient_server import patient_mcp_server

logger = logging.getLogger(__name__)


class MCPClient:
    """MCP Client manager that routes requests to independent MCP Servers."""

    def __init__(self):
        self._servers: Dict[str, MCPServer] = {
            "patient": patient_mcp_server,
            "knowledge": knowledge_mcp_server,
            "communication": communication_mcp_server,
        }

    def call_tool(self, server_name: str, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Invoke a tool on a registered MCP Server synchronously.

        Args:
            server_name: The identifier of the MCP server ('patient', 'knowledge', 'communication').
            tool_name: The name of the tool to execute.
            arguments: Keyword arguments passed to the tool.

        Returns:
            Dict containing the parsed response payload.
        """
        if server_name not in self._servers:
            raise ValueError(f"Unknown MCP Server: '{server_name}'. Available: {list(self._servers.keys())}")

        server = self._servers[server_name]
        logger.info("MCP Client invoking tool '%s' on MCP Server '%s'", tool_name, server.name)

        try:
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                loop = None

            if loop and loop.is_running():
                future = asyncio.run_coroutine_threadsafe(server.call_tool(tool_name, arguments), loop)
                result = future.result()
            else:
                result = asyncio.run(server.call_tool(tool_name, arguments))

            if result.is_error:
                error_msg = result.content[0].text if result.content else "MCP execution error"
                logger.error("MCP Server '%s' tool '%s' returned error: %s", server.name, tool_name, error_msg)
                return {"error": error_msg}

            if result.content and len(result.content) > 0:
                raw_text = result.content[0].text
                try:
                    return json.loads(raw_text)
                except json.JSONDecodeError:
                    return {"result": raw_text}

            return {}
        except Exception as e:
            logger.exception("Error executing MCP tool '%s' on '%s': %s", tool_name, server_name, e)
            raise e


mcp_client = MCPClient()
