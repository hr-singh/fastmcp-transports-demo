# FastMCP Transports Demo

A small, runnable sample showing how to:

1. **Configure STDIO and HTTP transports** with [FastMCP](https://gofastmcp.com) to connect MCP clients and servers.
2. **Make asynchronous requests** to an MCP server — list tools, call tools, and run calls concurrently with `asyncio.gather`.
3. **Call the [Context7](https://context7.com/) MCP server** (up-to-date library docs formatted for LLMs) over both **STDIO** and **HTTP**.

Tested with Python 3.13, FastMCP 4.2.6, Node.js 24.

```
fastmcp-transports-demo/
├── server/
│   └── toolbox_server.py     # one FastMCP server, runnable over stdio OR http
├── clients/
│   ├── common.py             # shared async demo: list_tools, call_tool, gather, errors
│   ├── stdio_client.py       # StdioTransport  -> spawns the server as a subprocess
│   └── http_client.py        # StreamableHttpTransport -> connects to http://127.0.0.1:8000/mcp
└── context7/
    ├── context7_common.py    # resolve-library-id -> query-docs workflow
    ├── context7_stdio.py     # spawns `npx -y @upstash/context7-mcp` over STDIO
    └── context7_http.py      # connects to https://mcp.context7.com/mcp over HTTP
```

## Setup

Replace `<path-to>` with the folder where you cloned or copied this project.

```powershell
cd <path-to>\fastmcp-transports-demo
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Node.js 18+ (`npx`) is needed only for the Context7 STDIO demo.
A Context7 API key is optional — copy `.env.example` to `.env` and fill in `CONTEXT7_API_KEY`, or pass `--api-key`.

## 1. STDIO vs HTTP transports

| | STDIO | Streamable HTTP |
|---|---|---|
| Server side | `mcp.run(transport="stdio")` | `mcp.run(transport="http", host=..., port=...)` |
| Client side | `StdioTransport(command, args)` | `StreamableHttpTransport(url, headers)` |
| Who starts the server | The client (subprocess) | You — it's a standalone service |
| Clients per server | One | Many, local or remote |
| Good for | Local tools, IDE/desktop integrations | Shared/remote/production services |

The server ([server/toolbox_server.py](server/toolbox_server.py)) is identical for both — only the `run()` call changes.

**STDIO** — the client launches the server itself:

```powershell
python clients/stdio_client.py
```

**HTTP** — start the server, then connect from another terminal:

```powershell
python server/toolbox_server.py --transport http --port 8000
```

```powershell
python clients/http_client.py --url http://127.0.0.1:8000/mcp
```

## 2. Async requests

Both clients run the same coroutine, [clients/common.py](clients/common.py), so you can see that the code using the client doesn't depend on the transport:

```python
async with Client(transport) as client:
    tools = await client.list_tools()
    result = await client.call_tool("add", {"a": 2, "b": 40})   # result.data == 42.0

    # concurrent calls over one session
    results = await asyncio.gather(
        *(client.call_tool("slow_square", {"n": n}) for n in range(1, 6))
    )
```

Sample output (same for both transports):

```
== Concurrent tool calls (asyncio.gather) ==
  slow_square(1..5) -> [1, 4, 9, 16, 25]
  5 calls x 1s each finished in 1.02s (would be ~5s if sequential)
```

## 3. Context7 via STDIO and HTTP

Context7 has two tools, which you call in order:

1. `resolve-library-id(libraryName, query)` → returns a Context7 library ID such as `/vercel/next.js`
2. `query-docs(libraryId, query)` → returns current docs and code snippets for that library

```powershell
# STDIO: runs the Context7 server locally through npx
python context7/context7_stdio.py --library "next.js" --question "app router middleware"
```

```powershell
# HTTP: Context7's hosted endpoint, nothing installed locally
python context7/context7_http.py --library fastmcp --question "Streamable HTTP client transport"
```

Options for both: `--library`, `--question`, `--max-chars` (how much of the docs to print), `--api-key`.

How the API key is sent differs by transport:

- STDIO: as a CLI argument to the server process (`npx -y @upstash/context7-mcp --api-key <key>`)
- HTTP: as a request header (`StreamableHttpTransport(url, headers={"CONTEXT7_API_KEY": key})`)

## Notes / gotchas

- **Never `print()` to stdout in a STDIO server.** stdout carries the JSON-RPC stream, so anything else written there breaks it. Log to stderr instead.
- On Windows `npx` is really `npx.cmd`, so the STDIO demo looks it up with `shutil.which("npx")` instead of hard-coding the name.
- The first STDIO run of Context7 downloads the npm package, so `init_timeout` is set to 120s.
- Shortcuts: `Client("server/toolbox_server.py")` picks a Python STDIO transport and `Client("http://.../mcp")` picks Streamable HTTP. The demos build the transports explicitly so the configuration is easy to see.
- `client.ping()` returns *Method not found* on protocol `2026-07-28` with FastMCP 4, so these demos don't call it.
