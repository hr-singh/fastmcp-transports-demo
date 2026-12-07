"""
Context7 workflow shared by the STDIO and HTTP demos.

Context7 exposes two tools:
  1. resolve-library-id(libraryName, query) -> list of matching libraries + their
     Context7-compatible IDs, e.g. "/websites/fastapi_tiangolo"
  2. query-docs(libraryId, query)          -> up-to-date, LLM-formatted docs/snippets

The flow is always: resolve a library name to an ID, then query docs for that ID.
"""

from __future__ import annotations

import re

from fastmcp import Client


def text_of(result) -> str:
    return "\n".join(getattr(c, "text", "") for c in result.content)


def first_library_id(resolve_output: str) -> str | None:
    match = re.search(r"Context7-compatible library ID:\s*(\S+)", resolve_output)
    return match.group(1) if match else None


async def run_context7(client: Client, library: str, question: str, max_chars: int) -> None:
    print(f"Connected to: {client.server_info.name} {client.server_info.version or ''}".rstrip())

    tools = await client.list_tools()
    print(f"\n== {len(tools)} Context7 tool(s) ==")
    for tool in tools:
        params = list((tool.input_schema or {}).get("properties", {}).keys())
        print(f"  - {tool.name}({', '.join(params)})")

    # Step 1: library name -> Context7 library ID
    print(f"\n== resolve-library-id: {library!r} ==")
    resolved = await client.call_tool(
        "resolve-library-id", {"libraryName": library, "query": question}
    )
    resolved_text = text_of(resolved)
    library_id = first_library_id(resolved_text)
    print("\n".join(resolved_text.splitlines()[:8]))
    if not library_id:
        print("Could not find a library ID in the response; stopping.")
        return
    print(f"\n-> using library ID: {library_id}")

    # Step 2: fetch documentation for that ID
    print(f"\n== query-docs: {question!r} ==")
    docs = await client.call_tool("query-docs", {"libraryId": library_id, "query": question})
    docs_text = text_of(docs)
    print(docs_text[:max_chars])
    if len(docs_text) > max_chars:
        print(f"\n... [truncated, {len(docs_text):,} chars total - use --max-chars to see more]")


def add_common_args(parser) -> None:
    parser.add_argument("--library", default="fastmcp", help="Library/framework name to look up")
    parser.add_argument(
        "--question",
        default="How do I create a client with the Streamable HTTP transport?",
        help="What you want to know from the docs",
    )
    parser.add_argument("--max-chars", type=int, default=2500, help="Truncate printed docs")
    parser.add_argument(
        "--api-key",
        default=None,
        help="Context7 API key (optional; higher rate limits). Falls back to $CONTEXT7_API_KEY",
    )
