"""CLI for mcp-stdio-scaffold."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import McpServer


def build_parser():
    p = argparse.ArgumentParser(
        prog="mcp-stdio-scaffold", description="Minimal MCP-style stdio server scaffold."
    )
    sub = p.add_subparsers(dest="command", required=True)
    serve = sub.add_parser("serve", help="serve JSON-RPC on stdin/stdout")
    serve.add_argument("--name", default="mcp-stdio-scaffold")
    sub.add_parser("demo", help="print a demo initialize response")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def make_demo_server(name="mcp-stdio-scaffold"):
    server = McpServer(name)

    @server.tool(
        "echo",
        "Echo text back",
        {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    )
    def echo(text):
        return text

    return server


def main(argv=None):
    args = build_parser().parse_args(argv)
    server = make_demo_server(getattr(args, "name", "mcp-stdio-scaffold"))
    if args.command == "demo":
        print(
            json.dumps(
                server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
                indent=2,
            )
        )
        return 0
    server.serve_stdio(sys.stdin, sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
