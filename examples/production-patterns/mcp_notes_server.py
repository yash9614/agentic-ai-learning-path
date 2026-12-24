"""MCP Notes Server: tools, prompts, resources, a resource template and subscriptions.

Uses the official MCP Python SDK (mcp>=1.30) with its built-in FastMCP.
The course used the standalone `fastmcp` package (`from fastmcp import FastMCP`,
transport="http"); the decorators are the same, only the import and the
transport name ("streamable-http") differ.

Run:  python mcp_notes_server.py        -> http://127.0.0.1:8000/mcp
"""
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Notes Server")

notes: list[str] = ["Learn what MCP is", "Build an MCP server"]
tasks: list[str] = ["Buy milk", "Record the MCP video"]

# --- subscriptions ---------------------------------------------------------
# FastMCP has no decorator for subscribe/unsubscribe, so use the low-level
# server it wraps. `_mcp_server` is private: pin the SDK version.
low_level_server = mcp._mcp_server

# A set per URI makes subscribe idempotent and unsubscribe safe.
subscribers: dict[str, set] = {"notes://all": set(), "tasks://all": set()}


@low_level_server.subscribe_resource()
async def on_subscribe(uri) -> None:
    key = str(uri)
    if key not in subscribers:
        raise ValueError(f"Unknown resource: {key}")
    subscribers[key].add(low_level_server.request_context.session)


@low_level_server.unsubscribe_resource()
async def on_unsubscribe(uri) -> None:
    subscribers.get(str(uri), set()).discard(low_level_server.request_context.session)


async def tell_subscribers(uri: str) -> None:
    """Send notifications/resources/updated (only the URI) to each subscriber."""
    dead = []
    for session in list(subscribers.get(uri, set())):
        try:
            await session.send_resource_updated(uri)
        except Exception:  # client went away: drop it instead of failing the write
            dead.append(session)
    for session in dead:
        subscribers[uri].discard(session)


# --- tools (model-controlled, may write) -----------------------------------
@mcp.tool()
async def add_note(text: str) -> str:
    """Save a new note."""
    notes.append(text)
    await tell_subscribers("notes://all")
    return f"Saved {text}"


@mcp.tool()
async def add_task(text: str) -> str:
    """Save a new task."""
    tasks.append(text)
    await tell_subscribers("tasks://all")
    return f"Saved: {text}"


# --- prompts (user-controlled templates) -----------------------------------
@mcp.prompt()
def explain_topic(topic: str) -> str:
    """A prompt that asks the LLM to explain a topic simply."""
    return f"Explain {topic} to a beginner in 3 short bullet points."


@mcp.prompt()
def quiz_me(topic: str) -> str:
    """A prompt that asks the LLM to make a short quiz on a topic."""
    return f"Ask me 3 short quiz questions about {topic}. Do not give the answers."


# --- resources (application-controlled, read-only) -------------------------
@mcp.resource("notes://all")
def all_notes() -> str:
    """All saved notes."""
    return "\n".join(notes)


@mcp.resource("tasks://all")
def all_tasks() -> str:
    """All saved tasks."""
    return "\n".join(tasks)


@mcp.resource("notes://{index}")
def one_note(index: int) -> str:
    """One note, chosen by its position."""
    if not 0 <= index < len(notes):
        raise ValueError(f"No note at index {index}")
    return notes[index]


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
