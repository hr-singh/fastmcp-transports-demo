"""
Connect to the toolbox server over Streamable HTTP.

Start the server first (separate terminal):

    python server/toolbox_server.py --transport http --port 8000

Then:

    python clients/http_client.py                       # default http://127.0.0.1:8000/mcp
    python clients/http_client.py --url http://host:port/mcp

With HTTP the server is an independent, long-running process; many clients
(local or remote) can connect to it at once.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

sys.path.insert(0, str(Path(__file__).parent))
from common import demo_toolbox  # noqa: E402


async def main(url: str) -> None:
    # Explicit transport configuration. Headers are where auth tokens,
    # API keys, tenant ids etc. go for remote servers.
    transport = StreamableHttpTransport(url=url, headers={"X-Demo-Client": "fastmcp-http-client"})
    # Shortcut: Client("http://127.0.0.1:8000/mcp") infers StreamableHttpTransport.

    print(f"[http] connecting to {url}")
    async with Client(transport, timeout=30) as client:
        await demo_toolbox(client)
    print("\n[http] session closed (server keeps running).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8000/mcp")
    asyncio.run(main(parser.parse_args().url))
