"""
A small FastMCP server that can be served over either STDIO or HTTP.

    python server/toolbox_server.py                       # STDIO (default)
    python server/toolbox_server.py --transport http      # Streamable HTTP on :8000/mcp

The *same* server object is exposed over both transports - only the
`mcp.run(...)` call changes. That is the main point of this file.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from datetime import datetime, timezone

from fastmcp import FastMCP

mcp = FastMCP(
    name="toolbox",
    instructions="A demo toolbox with math, text and time utilities.",
)


@mcp.tool
def add(a: float, b: float) -> float:
    """Add two numbers and return the sum."""
    return a + b


@mcp.tool
def word_stats(text: str) -> dict:
    """Return word, character and unique-word counts for a piece of text."""
    words = text.split()
    return {
        "words": len(words),
        "characters": len(text),
        "unique_words": len({w.lower().strip(".,!?;:") for w in words}),
    }


@mcp.tool
def utc_now() -> str:
    """Return the current UTC time in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@mcp.tool
async def slow_square(n: int, delay_seconds: float = 1.0) -> int:
    """Square a number after an artificial async delay.

    Used by the clients to show that concurrent (asyncio.gather) tool calls
    overlap instead of running one after another.
    """
    await asyncio.sleep(delay_seconds)
    return n * n


def main() -> None:
    parser = argparse.ArgumentParser(description="FastMCP toolbox server")
    parser.add_argument("--transport", choices=["stdio", "http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.transport == "stdio":
        # STDIO: the client launches this process and talks JSON-RPC over
        # stdin/stdout. Never print() to stdout here - it would corrupt the
        # protocol stream. Log to stderr instead.
        print("[toolbox] serving over STDIO", file=sys.stderr)
        mcp.run(transport="stdio", show_banner=False)
    else:
        # HTTP: a long-running server; any number of clients connect to
        # http://<host>:<port>/mcp using the Streamable HTTP transport.
        mcp.run(transport="http", host=args.host, port=args.port, show_banner=False)


if __name__ == "__main__":
    main()
