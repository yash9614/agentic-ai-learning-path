"""Client for the Notes Server (course MCP_Project), using langchain-mcp-adapters.

Runs the four course demos in order. The prompts, resources and subscription
demos need no LLM. The tools demo and the prompt-answering step call an LLM only
if GROQ_API_KEY (default, open-weight model on Groq) or OPENAI_API_KEY is set;
otherwise they are skipped with a message.

    uv run server.py        # terminal 1 (Streamable HTTP)
    uv run client.py        # terminal 2
    uv run client.py --stdio  # launches server.py itself over stdio
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from mcp.types import ResourceUpdatedNotification, ServerNotification

load_dotenv()

updates: list[str] = []


def make_llm():
    """Groq by default; OpenAI only if GROQ_API_KEY is absent and OPENAI_API_KEY is set."""
    if os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq

        return ChatGroq(model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"), temperature=0)
    if os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)
    return None


async def on_server_message(message):
    if isinstance(message, ServerNotification) and isinstance(message.root, ResourceUpdatedNotification):
        uri = str(message.root.params.uri)
        updates.append(uri)
        print("  >>> SERVER SAYS:", uri, "was updated!")


def make_client(stdio: bool) -> MultiServerMCPClient:
    if stdio:
        conn = {"transport": "stdio", "command": sys.executable, "args": [str(Path(__file__).with_name("server.py")), "--stdio"], "session_kwargs": {"message_handler": on_server_message}}
    else:
        conn = {"transport": "streamable_http", "url": os.getenv("MCP_URL", "http://127.0.0.1:8000/mcp/"), "session_kwargs": {"message_handler": on_server_message}}
    return MultiServerMCPClient({"notes": conn})


async def use_tools(client, llm):
    print("\n== tools ==")
    tools = await client.get_tools()
    print("tools:", sorted(t.name for t in tools))
    by_name = {t.name: t for t in tools}
    print("add(15, 27) ->", await by_name["add"].ainvoke({"a": 15, "b": 27}))
    if llm is None:
        print("(no GROQ_API_KEY / OPENAI_API_KEY: skipping the LLM tool-calling demo)")
        return
    from langchain_core.messages import HumanMessage, ToolMessage

    llm_with_tools = llm.bind_tools(tools)
    messages = [HumanMessage("What is 15 + 27?")]
    ai = await llm_with_tools.ainvoke(messages)
    messages.append(ai)
    for call in ai.tool_calls:
        result = await by_name[call["name"]].ainvoke(call["args"])
        text = result[0]["text"] if isinstance(result, list) else str(result)
        messages.append(ToolMessage(content=text, tool_call_id=call["id"], name=call["name"]))
    print("LLM answer:", (await llm_with_tools.ainvoke(messages)).content)


async def use_prompts(client, llm):
    print("\n== prompts ==")
    async with client.session("notes") as session:
        listed = await session.list_prompts()
    print("prompts:", sorted(p.name for p in listed.prompts))
    msgs = await client.get_prompt("notes", "explain_topic", arguments={"topic": "Model Context Protocol (MCP)"})
    print("explain_topic ->", msgs[0].content)
    msgs = await client.get_prompt("notes", "quiz_me", arguments={"topic": "Python lists"})
    print("quiz_me ->", msgs[0].content)
    if llm is not None:
        print("LLM answer:", (await llm.ainvoke(msgs)).content)


async def use_resources(client):
    print("\n== resources and templates ==")
    for blob in await client.get_resources():
        print("resource:", blob.metadata["uri"])
    async with client.session("notes") as session:
        templates = await session.list_resource_templates()
    print("templates:", [t.uriTemplate for t in templates.resourceTemplates])
    for uri in ("notes://all", "notes://1", "tasks://all"):
        blob = (await client.get_resources("notes", uris=[uri]))[0]
        print(f"{uri} ->", blob.as_string().replace("\n", " | "))


async def subscribe_unsubscribe(client):
    print("\n== subscriptions ==")
    async with client.session("notes") as session:
        await session.subscribe_resource("notes://all")
        await session.call_tool("add_note", {"text": "Learn subscriptions"})
        await asyncio.sleep(1)
        await session.call_tool("add_task", {"text": "Learn subscriptions"})  # different URI: no notification expected
        await asyncio.sleep(1)
        result = await session.read_resource("tasks://all")
        print("New tasks:", result.contents[0].text.replace("\n", " | "))
        await session.unsubscribe_resource("notes://all")
        await session.call_tool("add_note", {"text": "Nobody is told about this one"})
        await asyncio.sleep(1)
    print("notifications received:", updates)


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stdio", action="store_true")
    args = parser.parse_args()
    client = make_client(args.stdio)
    llm = make_llm()
    await use_tools(client, llm)
    await use_prompts(client, llm)
    await use_resources(client)
    await subscribe_unsubscribe(client)


if __name__ == "__main__":
    asyncio.run(main())
