import io
import json

from mcp_stdio_scaffold import McpClient, McpServer
from mcp_stdio_scaffold.cli import main


def make_server():
    server = McpServer()

    @server.tool(
        "add",
        "Add numbers",
        {"type": "object", "properties": {"a": {"type": "number"}, "b": {"type": "number"}}},
    )
    def add(a, b):
        return a + b

    return server


def test_initialize_and_tools():
    server = make_server()
    init = server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init["result"]["protocolVersion"] == "2024-11-05"
    tools = server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})["result"]["tools"]
    assert tools[0]["name"] == "add"


def test_tool_call_and_errors():
    server = make_server()
    ok = server.handle(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": "add", "arguments": {"a": 2, "b": 3}},
        }
    )
    assert json.loads(ok["result"]["content"][0]["text"]) == 5
    bad = server.handle(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "nope", "arguments": {}},
        }
    )
    assert bad["error"]["code"] == -32602
    assert server.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None


def test_stdio_loop():
    server = make_server()
    stdin = io.StringIO('{"jsonrpc":"2.0","id":1,"method":"ping"}\n')
    stdout = io.StringIO()
    server.serve_stdio(stdin, stdout)
    assert json.loads(stdout.getvalue())["result"] == {}


def test_client_roundtrip():
    client_out = io.StringIO()
    requests = io.StringIO('{"jsonrpc":"2.0","id":1,"result":{"ok":true}}\n')

    client = McpClient(requests, client_out)
    assert client.request("ping") == {"ok": True}
    assert '"method": "ping"' in client_out.getvalue()


def test_cli_demo(capsys):
    assert main(["demo"]) == 0
    assert "protocolVersion" in capsys.readouterr().out
