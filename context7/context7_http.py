"""
Call Context7 tools over Streamable HTTP (Context7's hosted remote server).

    python context7/context7_http.py
    python context7/context7_http.py --library react --question "useEffect cleanup"

Nothing is installed or spawned locally: the client connects straight to
https://mcp.context7.com/mcp. An API key is optional and is sent as a header.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

sys.path.insert(0, str(Path(__file__).parent))
from context7_common import add_common_args, run_context7  # noqa: E402

CONTEXT7_URL = "https://mcp.context7.com/mcp"


async def main(args) -> None:
    headers: dict[str, str] = {}
    api_key = args.api_key or os.getenv("CONTEXT7_API_KEY")
    if api_key:
        headers["CONTEXT7_API_KEY"] = api_key

    transport = StreamableHttpTransport(url=args.url, headers=headers)
    print(f"[context7 http] connecting to {args.url}{' (with API key)' if api_key else ''}")

    async with Client(transport, timeout=60) as client:
        await run_context7(client, args.library, args.question, args.max_chars)


if __name__ == "__main__":
    load_dotenv()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(parser)
    parser.add_argument("--url", default=CONTEXT7_URL)
    asyncio.run(main(parser.parse_args()))
