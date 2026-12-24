"""Offline test for the course MCP project. No LLM key needed.

    uv run test_offline.py

Checks, over Streamable HTTP and over stdio:
- tools, prompts, resources and resource templates are listed
- a prompt and a template resource can be fetched
- subscribing to notes://all and adding a note delivers exactly one update notification
- adding a task (different URI) and adding a note after unsubscribe deliver none
"""

import asyncio
import socket
import subprocess
import sys
import time
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient
from mcp.types import ResourceUpdatedNotification, ServerNotification

HERE = Path(__file__).parent
updates: list[str] = []
results: list[tuple[str, bool]] = []


def check(name: str, ok: bool) -> None:
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name)


async def on_message(message):
    if isinstance(message, ServerNotification) and isinstance(message.root, ResourceUpdatedNotification):
        updates.append(str(message.root.params.uri))


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


async def exercise(client: MultiServerMCPClient, label: str) -> None:
    tools = sorted(t.name for t in await client.get_tools())
    check(f"{label}: tools listed {tools}", tools == ["add", "add_note", "add_task"])
    resources = sorted(str(b.metadata["uri"]) for b in await client.get_resources())
    check(f"{label}: resources listed {resources}", resources == ["notes://all", "tasks://all"])
    async with client.session("notes") as session:
        prompts = sorted(p.name for p in (await session.list_prompts()).prompts)
        templates = [t.uriTemplate for t in (await session.list_resource_templates()).resourceTemplates]
        check(f"{label}: prompts listed {prompts}", prompts == ["explain_topic", "quiz_me"])
        check(f"{label}: templates listed {templates}", templates == ["notes://{index}"])
        prompt = await session.get_prompt("quiz_me", {"topic": "Python lists"})
        check(f"{label}: prompt fetched", "quiz questions about Python lists" in prompt.messages[0].content.text)
        one = await session.read_resource("notes://1")
        check(f"{label}: template resource notes://1 read", one.contents[0].text == "Build an MCP server")

        updates.clear()
        await session.subscribe_resource("notes://all")
        await session.call_tool("add_note", {"text": "Learn subscriptions"})
        await asyncio.sleep(1.0)
        check(f"{label}: exactly one update after subscribed change ({updates})", updates == ["notes://all"])
        await session.call_tool("add_task", {"text": "Different URI"})
        await asyncio.sleep(1.0)
        check(f"{label}: no update for unsubscribed URI tasks://all ({updates})", updates == ["notes://all"])
        await session.unsubscribe_resource("notes://all")
        await session.call_tool("add_note", {"text": "After unsubscribe"})
        await asyncio.sleep(1.0)
        check(f"{label}: no update after unsubscribe ({updates})", updates == ["notes://all"])


async def main() -> int:
    port = free_port()
    proc = subprocess.Popen([sys.executable, str(HERE / "server.py"), "--port", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                    break
            except OSError:
                time.sleep(0.2)
        http = MultiServerMCPClient({"notes": {"transport": "streamable_http", "url": f"http://127.0.0.1:{port}/mcp/", "session_kwargs": {"message_handler": on_message}}})
        await exercise(http, "http")
    finally:
        proc.terminate()
        proc.wait(timeout=10)

    stdio = MultiServerMCPClient({"notes": {"transport": "stdio", "command": sys.executable, "args": [str(HERE / "server.py"), "--stdio"], "session_kwargs": {"message_handler": on_message}}})
    await exercise(stdio, "stdio")

    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
