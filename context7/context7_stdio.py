"""
Call Context7 tools over STDIO.

    python context7/context7_stdio.py
    python context7/context7_stdio.py --library "next.js" --question "app router middleware"

The client spawns the Context7 MCP server locally with
`npx -y @upstash/context7-mcp` (requires Node.js 18+) and speaks MCP over
its stdin/stdout. The local server then calls the Context7 API for you.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import shutil
import sys
from pathlib import Path

from dotenv import load_dotenv
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

sys.path.insert(0, str(Path(__file__).parent))
from context7_common import add_common_args, run_context7  # noqa: E402


async def main(args) -> None:
    npx = shutil.which("npx")  # resolves to npx.cmd on Windows
    if not npx:
        sys.exit("npx not found - install Node.js 18+ to run the Context7 STDIO server.")

    server_args = ["-y", "@upstash/context7-mcp@latest"]
    api_key = args.api_key or os.getenv("CONTEXT7_API_KEY")
    if api_key:
        server_args += ["--api-key", api_key]

    transport = StdioTransport(command=npx, args=server_args)
    print(f"[context7 stdio] launching: npx {' '.join(server_args[:2])}"
          f"{' --api-key ***' if api_key else ''}")

    # The first run downloads the npm package, so allow a generous init timeout.
    async with Client(transport, timeout=60, init_timeout=120) as client:
        await run_context7(client, args.library, args.question, args.max_chars)


if __name__ == "__main__":
    load_dotenv()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_common_args(parser)
    asyncio.run(main(parser.parse_args()))
