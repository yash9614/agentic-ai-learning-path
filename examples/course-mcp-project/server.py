"""Notes Server from the course MCP_Project, rebuilt on the low-level MCP SDK Server.

Why the low-level server? Resource subscriptions need handlers for
``resources/subscribe`` and ``resources/unsubscribe``. FastMCP (both the
standalone ``fastmcp`` package used in the course and ``mcp.server.fastmcp``)
has no public decorator for them; the course reached the wrapped server through
the private ``mcp._mcp_server`` attribute, which can break on upgrade. The
low-level ``mcp.server.lowlevel.Server`` exposes ``subscribe_resource()`` and
``unsubscribe_resource()`` publicly, so this version uses it directly.

Run:
    uv run server.py                 # Streamable HTTP on http://127.0.0.1:8000/mcp
    uv run server.py --stdio         # stdio transport (client launches the server)
"""

from __future__ import annotations

import argparse
import contextlib
import re
from collections.abc import AsyncIterator

import anyio
import mcp.types as types
from mcp.server.lowlevel import NotificationOptions, Server
from mcp.types import ServerCapabilities
from mcp.server.stdio import stdio_server

server = Server("Notes Server", version="1.0.0")

notes: list[str] = ["Learn what MCP is", "Build an MCP server"]
tasks: list[str] = ["Buy milk", "Record the MCP video"]

SUBSCRIBABLE = {"notes://all", "tasks://all"}
# Sets, not lists: a session that subscribes twice is stored once, and
# unsubscribing a session that never subscribed is harmless.
subscribers: dict[str, set] = {uri: set() for uri in SUBSCRIBABLE}


# ---------------------------------------------------------------- tools
TOOLS = [
    types.Tool(
        name="add",
        description="Add two numbers.",
        inputSchema={"type": "object", "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}}, "required": ["a", "b"]},
    ),
    types.Tool(
        name="add_note",
        description="Save a new note.",
        inputSchema={"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    ),
    types.Tool(
        name="add_task",
        description="Save a new task.",
        inputSchema={"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
    ),
]


@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return TOOLS


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "add":
        return [types.TextContent(type="text", text=str(int(arguments["a"]) + int(arguments["b"])))]
    if name == "add_note":
        notes.append(str(arguments["text"]))
        await tell_subscribers("notes://all")
        return [types.TextContent(type="text", text=f"Saved {arguments['text']}")]
    if name == "add_task":
        tasks.append(str(arguments["text"]))
        await tell_subscribers("tasks://all")
        return [types.TextContent(type="text", text=f"Saved: {arguments['text']}")]
    raise ValueError(f"Unknown tool: {name}")


# ---------------------------------------------------------------- prompts
PROMPTS = {
    "explain_topic": "Explain {topic} to a beginner in 3 short bullet points.",
    "quiz_me": "Ask me 3 short quiz questions about {topic}. Do not give the answers.",
}


@server.list_prompts()
async def list_prompts() -> list[types.Prompt]:
    return [
        types.Prompt(name="explain_topic", description="Explain a topic simply.", arguments=[types.PromptArgument(name="topic", required=True)]),
        types.Prompt(name="quiz_me", description="Make a short quiz on a topic.", arguments=[types.PromptArgument(name="topic", required=True)]),
    ]


@server.get_prompt()
async def get_prompt(name: str, arguments: dict[str, str] | None) -> types.GetPromptResult:
    if name not in PROMPTS:
        raise ValueError(f"Unknown prompt: {name}")
    topic = (arguments or {}).get("topic", "")
    return types.GetPromptResult(
        description=PROMPTS[name],
        messages=[types.PromptMessage(role="user", content=types.TextContent(type="text", text=PROMPTS[name].format(topic=topic)))],
    )


# ---------------------------------------------------------------- resources
@server.list_resources()
async def list_resources() -> list[types.Resource]:
    return [
        types.Resource(uri="notes://all", name="all_notes", description="All saved notes.", mimeType="text/plain"),
        types.Resource(uri="tasks://all", name="all_tasks", description="All saved tasks.", mimeType="text/plain"),
    ]


@server.list_resource_templates()
async def list_resource_templates() -> list[types.ResourceTemplate]:
    return [types.ResourceTemplate(uriTemplate="notes://{index}", name="one_note", description="One note, chosen by its position.", mimeType="text/plain")]


@server.read_resource()
async def read_resource(uri) -> str:
    uri = str(uri)
    if uri == "notes://all":
        return "\n".join(notes)
    if uri == "tasks://all":
        return "\n".join(tasks)
    match = re.fullmatch(r"notes://(\d+)", uri)
    if match:
        index = int(match.group(1))
        if index >= len(notes):
            raise ValueError(f"No note at index {index}")
        return notes[index]
    raise ValueError(f"Unknown resource: {uri}")


# ---------------------------------------------------------------- subscriptions
@server.subscribe_resource()
async def on_subscribe(uri) -> None:
    uri = str(uri)
    if uri not in subscribers:
        raise ValueError(f"Resource cannot be subscribed to: {uri}")
    subscribers[uri].add(server.request_context.session)
    print(f"[server] a client subscribed to {uri}")


@server.unsubscribe_resource()
async def on_unsubscribe(uri) -> None:
    subscribers.get(str(uri), set()).discard(server.request_context.session)
    print(f"[server] a client unsubscribed from {uri}")


async def tell_subscribers(uri: str) -> None:
    """Push ``notifications/resources/updated`` to every session subscribed to uri."""
    live = []
    for session in list(subscribers[uri]):
        try:
            await session.send_resource_updated(uri)
            live.append(session)
        except Exception:  # client went away: drop it instead of failing the write
            pass
    subscribers[uri] = set(live)
    print(f"[server] {uri} changed, told {len(live)} subscriber(s)")


# Advertise resources.subscribe = true. The SDK's default capability builder
# reports subscribe=False even when subscribe handlers are registered.
_default_get_capabilities = server.get_capabilities


def get_capabilities(notification_options: NotificationOptions, experimental_capabilities: dict) -> ServerCapabilities:
    caps = _default_get_capabilities(notification_options, experimental_capabilities)
    if caps.resources is not None:
        caps.resources.subscribe = True
    return caps


server.get_capabilities = get_capabilities  # type: ignore[method-assign]


# ---------------------------------------------------------------- transports
async def run_stdio() -> None:
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


def run_http(host: str, port: int) -> None:
    import uvicorn
    from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
    from starlette.applications import Starlette
    from starlette.routing import Mount

    manager = StreamableHTTPSessionManager(app=server)

    async def asgi(scope, receive, send):
        await manager.handle_request(scope, receive, send)

    @contextlib.asynccontextmanager
    async def lifespan(app) -> AsyncIterator[None]:
        async with manager.run():
            yield

    app = Starlette(routes=[Mount("/mcp", app=asgi)], lifespan=lifespan)
    uvicorn.run(app, host=host, port=port, log_level="warning")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stdio", action="store_true", help="use the stdio transport instead of Streamable HTTP")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.stdio:
        anyio.run(run_stdio)
    else:
        run_http(args.host, args.port)
