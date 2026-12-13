"""Minimal JSON-RPC 2.0 MCP-style server and client over stdio."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

PROTOCOL_VERSION = "2024-11-05"


@dataclass
class Tool:
    name: str
    description: str
    input_schema: dict
    handler: Callable[..., Any]


class McpServer:
    def __init__(self, name="mcp-stdio-scaffold", version="0.1.0"):
        self.name = name
        self.version = version
        self.tools: dict[str, Tool] = {}

    def tool(self, name, description="", input_schema=None):
        def decorator(fn):
            self.tools[name] = Tool(
                name, description, input_schema or {"type": "object", "properties": {}}, fn
            )
            return fn

        return decorator

    def register(self, name, fn, description="", input_schema=None):
        self.tools[name] = Tool(
            name, description, input_schema or {"type": "object", "properties": {}}, fn
        )
        return fn

    def handle(self, message):
        if not isinstance(message, dict):
            return self._error(None, -32600, "Invalid Request")
        method = message.get("method")
        msg_id = message.get("id")
        params = message.get("params") or {}
        if method is None:
            return self._error(msg_id, -32600, "Missing method")
        if str(method).startswith("notifications/"):
            return None
        try:
            if method == "initialize":
                result = {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": self.name, "version": self.version},
                }
            elif method == "tools/list":
                result = {
                    "tools": [
                        {
                            "name": t.name,
                            "description": t.description,
                            "inputSchema": t.input_schema,
                        }
                        for t in self.tools.values()
                    ]
                }
            elif method == "tools/call":
                result = self.call_tool(params)
            elif method == "ping":
                result = {}
            else:
                return self._error(msg_id, -32601, f"Method not found: {method}")
        except Exception as exc:
            return self._error(msg_id, -32602, str(exc))
        if msg_id is None:
            return None
        return {"jsonrpc": "2.0", "id": msg_id, "result": result}

    def call_tool(self, params):
        name = params.get("name")
        args = params.get("arguments") or {}
        tool = self.tools.get(name)
        if tool is None:
            raise ValueError(f"unknown tool: {name}")
        value = tool.handler(**args)
        text = value if isinstance(value, str) else json.dumps(value, default=str)
        return {"content": [{"type": "text", "text": text}], "isError": False}

    def _error(self, msg_id, code, message):
        return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}

    def serve_stdio(self, stdin, stdout):
        for line in stdin:
            if not line.strip():
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                stdout.write(json.dumps(self._error(None, -32700, "Parse error")) + "\n")
                stdout.flush()
                continue
            response = self.handle(message)
            if response is not None:
                stdout.write(json.dumps(response) + "\n")
                stdout.flush()


class McpClient:
    def __init__(self, stdin, stdout):
        self.stdin = stdin
        self.stdout = stdout
        self._next_id = 1

    def request(self, method, params=None):
        msg_id = self._next_id
        self._next_id += 1
        message = {"jsonrpc": "2.0", "id": msg_id, "method": method, "params": params or {}}
        self.stdout.write(json.dumps(message) + "\n")
        self.stdout.flush()
        while True:
            line = self.stdin.readline()
            if not line:
                raise EOFError("server closed the stream")
            response = json.loads(line)
            if response.get("id") == msg_id:
                if "error" in response:
                    raise RuntimeError(response["error"]["message"])
                return response.get("result")

    def notify(self, method, params=None):
        self.stdout.write(
            json.dumps({"jsonrpc": "2.0", "method": method, "params": params or {}}) + "\n"
        )
        self.stdout.flush()

    def initialize(self):
        return self.request(
            "initialize",
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "mcp-stdio-scaffold-client", "version": "0.1.0"},
            },
        )

    def call_tool(self, name, arguments=None):
        return self.request("tools/call", {"name": name, "arguments": arguments or {}})
