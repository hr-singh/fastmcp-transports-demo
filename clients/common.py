"""Shared helpers used by every client script."""

from __future__ import annotations

import json
import time

from fastmcp import Client


def show_result(label: str, result) -> None:
    """Pretty-print a fastmcp CallToolResult."""
    # `.data` holds the structured, already-deserialised return value when the
    # tool declares an output schema (our toolbox tools do).
    if getattr(result, "data", None) is not None:
        value = result.data
    else:
        value = "\n".join(getattr(c, "text", str(c)) for c in result.content)
    if isinstance(value, (dict, list)):
        value = json.dumps(value, indent=2)
    print(f"  {label} -> {value}")


async def list_tools(client: Client) -> None:
    tools = await client.list_tools()
    print(f"\n== {len(tools)} tool(s) available ==")
    for tool in tools:
        params = list((tool.input_schema or {}).get("properties", {}).keys())
        first_line = (tool.description or "").strip().splitlines()[0] if tool.description else ""
        print(f"  - {tool.name}({', '.join(params)}): {first_line}")


async def demo_toolbox(client: Client) -> None:
    """Run the same sequence of async requests regardless of transport."""
    import asyncio

    print(f"Connected to server: {client.server_info.name}  (protocol {client.protocol_version})")

    await list_tools(client)

    print("\n== Sequential tool calls ==")
    show_result("add(2, 40)", await client.call_tool("add", {"a": 2, "b": 40}))
    show_result(
        "word_stats(...)",
        await client.call_tool("word_stats", {"text": "MCP makes tools portable. Tools, tools, tools!"}),
    )
    show_result("utc_now()", await client.call_tool("utc_now", {}))

    print("\n== Concurrent tool calls (asyncio.gather) ==")
    start = time.perf_counter()
    results = await asyncio.gather(
        *(client.call_tool("slow_square", {"n": n, "delay_seconds": 1.0}) for n in range(1, 6))
    )
    elapsed = time.perf_counter() - start
    print(f"  slow_square(1..5) -> {[r.data for r in results]}")
    print(f"  5 calls x 1s each finished in {elapsed:.2f}s (would be ~5s if sequential)")

    print("\n== Error handling ==")
    result = await client.call_tool("add", {"a": "not-a-number", "b": 1}, raise_on_error=False)
    print(f"  add('not-a-number', 1) -> is_error={result.is_error}")
