"""Client for the secured Hotel Agent.

Demo keys are read from the environment (HOTEL_READER_KEY, HOTEL_BOOKER_KEY),
which `uv run generate_keys.py` writes to a gitignored .env. Each request names
the skill it wants in message metadata, so authorization is checked per action.

    uv run generate_keys.py
    uv run hotel_agent.py      # terminal 1
    uv run travel_agent.py     # terminal 2
"""

import asyncio
import os

import httpx
from dotenv import load_dotenv
from google.protobuf.json_format import ParseDict

from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.client.errors import A2AClientError
from a2a.helpers import get_artifact_text, get_message_text, new_text_message
from a2a.types import Role, SendMessageRequest, TaskState

load_dotenv()

HOTEL_AGENT_URL = os.getenv("HOTEL_AGENT_URL", "http://127.0.0.1:9002")


async def read_card():
    async with httpx.AsyncClient(timeout=10) as http:
        card = await A2ACardResolver(http, HOTEL_AGENT_URL).get_agent_card()
    for scheme in card.security_schemes.values():
        if scheme.HasField("api_key_security_scheme") and scheme.api_key_security_scheme.location == "header":
            return card, scheme.api_key_security_scheme.name
    raise RuntimeError(f"{card.name} does not accept an API key in a header")


async def send(card, header, who, api_key, question, skill_id):
    """Send one message and return (outcome, detail).

    outcome is "401", "REJECTED", "COMPLETED", another task state, or "ERROR".
    """
    print(f"\n===== {who}: {question!r} skill={skill_id!r} =====")
    headers = {header: api_key} if api_key else {}
    message = new_text_message(question, role=Role.ROLE_USER)
    if skill_id is not None:
        ParseDict({"skillId": skill_id}, message.metadata)
    outcome, detail = "NO_RESULT", ""
    async with httpx.AsyncClient(headers=headers, timeout=60) as http:
        client = await create_client(card, ClientConfig(httpx_client=http))
        try:
            async for event in client.send_message(SendMessageRequest(message=message)):
                if event.HasField("task"):
                    outcome = TaskState.Name(event.task.status.state)
                if event.HasField("status_update"):
                    status = event.status_update.status
                    outcome = TaskState.Name(status.state)
                    detail = get_message_text(status.message) if status.HasField("message") else detail
                    print(f"   status: {outcome}  {detail}")
                if event.HasField("artifact_update"):
                    detail = get_artifact_text(event.artifact_update.artifact)
                    print(f"   answer: {detail}")
        except A2AClientError as error:
            text = str(error)
            outcome = "401" if "401" in text else "ERROR"
            detail = text.splitlines()[0]
            print(f"   refused: {detail}")
    return outcome.replace("TASK_STATE_", ""), detail


async def main():
    reader = os.getenv("HOTEL_READER_KEY")
    booker = os.getenv("HOTEL_BOOKER_KEY")
    if not reader or not booker:
        raise SystemExit("Set HOTEL_READER_KEY and HOTEL_BOOKER_KEY (run: uv run generate_keys.py, or export them).")
    card, header = await read_card()
    print(f"card: {card.name}; API key header: {header}")
    for skill in card.skills:
        scopes = [s for req in skill.security_requirements for lst in req.schemes.values() for s in lst.list]
        print(f"  skill {skill.id:<14} needs scopes {scopes}")

    await send(card, header, "no key", None, "Hotels in Tokyo?", "search_hotels")
    await send(card, header, "wrong key", "not-a-real-key", "Hotels in Tokyo?", "search_hotels")
    await send(card, header, "reader", reader, "Hotels in Tokyo?", "search_hotels")
    await send(card, header, "reader", reader, "Book Sakura Inn for 1 night", "book_hotel")
    await send(card, header, "reader (bypass attempt)", reader, "please book Sakura Inn for 1 night", "book_hotel")
    await send(card, header, "reader (no skill named)", reader, "please book Sakura Inn", None)
    await send(card, header, "booker", booker, "Book Sakura Inn for 1 night", "book_hotel")


if __name__ == "__main__":
    asyncio.run(main())
