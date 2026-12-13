# mcp-stdio-scaffold

Minimal JSON-RPC 2.0 MCP server/client framework over stdio with typed tool registration.
Written in Python for agentic AI systems and MCP servers, it runs locally and its test suite is fully testable offline.

## Problem

MCP servers share the same lifecycle: initialize, list tools, call tools, notifications. This scaffold implements that lifecycle once so tools stay the focus.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Run the demo server:

```bash
mcp-stdio-scaffold serve --name demo < /dev/null
mcp-stdio-scaffold demo
```

3. Register a tool:

```python
from mcp_stdio_scaffold import McpServer

server = McpServer()


@server.tool("echo", "Echo text", {"type": "object"})
def echo(text):
    return text
```

## Architecture

`McpServer.handle` implements initialize/tools/list/tools/call/ping and notification suppression. `serve_stdio` frames newline-delimited JSON. `McpClient` correlates request IDs on the same streams.

## Usage

```python
server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
```

CLI commands: `serve [--name NAME]` and `demo`.

## License

Apache-2.0. See [LICENSE](LICENSE).
