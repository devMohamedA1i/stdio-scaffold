"""Minimal JSON-RPC MCP server/client framework."""

from .core import McpClient, McpServer, Tool

__version__ = "0.1.0"
__all__ = ["McpClient", "McpServer", "Tool"]
