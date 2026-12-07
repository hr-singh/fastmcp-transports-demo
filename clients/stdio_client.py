"""
Connect to the toolbox server over STDIO.

    python clients/stdio_client.py

With STDIO the *client owns the server process*: the transport spawns
`python server/toolbox_server.py` as a subprocess and exchanges JSON-RPC
messages over its stdin/stdout. No port, no network - ideal for local tools.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport

sys.path.insert(0, str(Path(__file__).parent))
from common import demo_toolbox  # noqa: E402

SERVER_SCRIPT = Path(__file__).resolve().parent.parent / "server" / "toolbox_server.py"


async def main() -> None:
    # Explicit transport configuration: which command to run and its args.
    transport = StdioTransport(
        command=sys.executable,  # the same venv python running this client
        args=[str(SERVER_SCRIPT), "--transport", "stdio"],
    )
    # Shortcut: Client("server/toolbox_server.py") infers PythonStdioTransport.

    print(f"[stdio] launching: {sys.executable} {SERVER_SCRIPT.name}")
    async with Client(transport) as client:  # spawns + initialises the session
        await demo_toolbox(client)
    print("\n[stdio] session closed, server subprocess terminated.")


if __name__ == "__main__":
    asyncio.run(main())
