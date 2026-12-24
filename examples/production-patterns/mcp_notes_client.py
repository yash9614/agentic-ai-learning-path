"""Client for mcp_notes_server.py: lists and reads prompts/resources and subscribes.

Start the server first:  python mcp_notes_server.py
Then:                    python mcp_notes_client.py

No LLM or API key is needed for this script.
"""
import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from mcp.types import ResourceUpdatedNotification, ServerNotification

URL = "http://127.0.0.1:8000/mcp"
updates: list[str] = []


async def on_message(message) -> None:
    """Called for every message the server pushes to this session."""
    if isinstance(message, ServerNotification) and isinstance(message.root, ResourceUpdatedNotification):
        uri = str(message.root.params.uri)
        updates.append(uri)
        print(f"  >>> server says {uri} was updated")


async def main() -> None:
    async with streamablehttp_client(URL) as (read, write, _):
        async with ClientSession(read, write, message_handler=on_message) as session:
            await session.initialize()

            print("tools:", [t.name for t in (await session.list_tools()).tools])
            print("prompts:", [p.name for p in (await session.list_prompts()).prompts])
            print("resources:", [str(r.uri) for r in (await session.list_resources()).resources])
            print("templates:", [t.uriTemplate for t in (await session.list_resource_templates()).resourceTemplates])

            prompt = await session.get_prompt("explain_topic", {"topic": "MCP"})
            print("prompt text:", prompt.messages[0].content.text)

            one = await session.read_resource("notes://1")
            print("notes://1 ->", one.contents[0].text)

            await session.subscribe_resource("notes://all")
            await session.call_tool("add_note", {"text": "Learn subscriptions"})
            await session.call_tool("add_task", {"text": "Not subscribed to tasks://all"})
            await asyncio.sleep(1)  # give notifications time to arrive
            print("notifications received:", updates, "(expect only notes://all)")

            tasks = await session.read_resource("tasks://all")
            print("tasks after add_task (no notification, but changed):\n" + tasks.contents[0].text)

            await session.unsubscribe_resource("notes://all")
            await session.call_tool("add_note", {"text": "Nobody is told about this one"})
            await asyncio.sleep(1)
            print("notifications after unsubscribe:", updates)


if __name__ == "__main__":
    asyncio.run(main())
