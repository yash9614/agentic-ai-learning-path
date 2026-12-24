"""A2A client for a2a_hotel_agent_server.py: reads the public card, then runs five calls.

Start the server with HOTEL_READER_KEY / HOTEL_BOOKER_KEY set, export the same
values here, then run:  python a2a_hotel_agent_client.py
"""
import asyncio
import os

import httpx

from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.client.errors import A2AClientError
from a2a.helpers import get_artifact_text, get_message_text, new_text_message
from a2a.types import Role, SendMessageRequest, TaskState

URL = os.getenv("HOTEL_AGENT_URL", "http://127.0.0.1:9002")
READER_KEY = os.getenv("HOTEL_READER_KEY")
BOOKER_KEY = os.getenv("HOTEL_BOOKER_KEY")


async def read_card():
    """Fetch the public card (no key) and discover which header carries the API key."""
    async with httpx.AsyncClient(timeout=10) as http:
        card = await A2ACardResolver(http, URL).get_agent_card()
    for scheme in card.security_schemes.values():
        if scheme.HasField("api_key_security_scheme") and scheme.api_key_security_scheme.location == "header":
            return card, scheme.api_key_security_scheme.name
    raise RuntimeError(f"{card.name} does not accept an API key in a header")


async def send(card, header, label, api_key, question, skill=None):
    print(f"\n===== {label}: {question!r} skill={skill} =====")
    headers = {header: api_key} if api_key else {}
    async with httpx.AsyncClient(headers=headers, timeout=60) as http:
        client = await create_client(card, ClientConfig(httpx_client=http))
        message = new_text_message(question, role=Role.ROLE_USER)
        if skill:  # structured request: name the skill explicitly
            from a2a.types import Part
            from google.protobuf.struct_pb2 import Value
            data = Value()
            data.struct_value.update({"skill": skill})
            message.parts.append(Part(data=data))
        artifacts, terminal = [], None
        try:
            async for event in client.send_message(SendMessageRequest(message=message)):
                if event.HasField("status_update"):
                    st = event.status_update.status
                    terminal = TaskState.Name(st.state)
                    note = get_message_text(st.message) if st.HasField("message") else ""
                    print(f"   status: {terminal} {note}")
                elif event.HasField("artifact_update"):
                    artifacts.append(get_artifact_text(event.artifact_update.artifact))
                elif event.HasField("task"):
                    terminal = TaskState.Name(event.task.status.state)
        except A2AClientError as error:
            print(f"   refused: {str(error).splitlines()[0]}")
            return
        print(f"   artifacts: {artifacts}  terminal: {terminal}")


async def main():
    card, header = await read_card()
    print(f"card: {card.name}; API key header: {header}")
    for skill in card.skills:
        scopes = [s for req in skill.security_requirements for lst in req.schemes.values() for s in lst.list]
        print(f"  skill {skill.id:<14} needs {scopes}")

    await send(card, header, "no key", None, "Hotels in Tokyo?")
    await send(card, header, "wrong key", "not-a-real-key", "Hotels in Tokyo?")
    await send(card, header, "reader", READER_KEY, "Hotels in Tokyo?")
    await send(card, header, "reader books", READER_KEY, "Book Sakura Inn", skill="book_hotel")
    await send(card, header, "booker books", BOOKER_KEY, "Book Sakura Inn", skill="book_hotel")


if __name__ == "__main__":
    asyncio.run(main())
