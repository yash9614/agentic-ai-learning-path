"""Hotel Agent with API-key authentication and action-level authorization.

Authentication (who are you?) happens in Starlette middleware: the X-API-Key
header is SHA-256 hashed and looked up. Missing or unknown keys get HTTP 401
before any task exists.

Authorization (what may you do?) happens in the executor, at the action level.
The client names the skill it wants in the message metadata
(``metadata.skillId`` = ``search_hotels`` or ``book_hotel``). The executor maps
that skill to its required scope. It never infers the action from the message
text: the course version used ``question.startswith("book")``, which a message
like "please book ..." slips past. A caller without the scope gets a task in
state REJECTED ("reject, don't fail"), which another agent can act on.
"""

import hashlib
import json
import os
import sys
from pathlib import Path

import uvicorn
from starlette.applications import Starlette
from starlette.authentication import (
    AuthCredentials,
    AuthenticationBackend,
    AuthenticationError,
    SimpleUser,
)
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.responses import JSONResponse

from google.protobuf.json_format import MessageToDict
from a2a.helpers import new_task_from_user_message, new_text_message, new_text_part
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import (
    APIKeySecurityScheme,
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
    SecurityRequirement,
    SecurityScheme,
    StringList,
)

HOST = os.getenv("HOTEL_HOST", "127.0.0.1")
PORT = int(os.getenv("HOTEL_PORT", "9002"))
PUBLIC_URL = os.getenv("HOTEL_PUBLIC_URL", f"http://{HOST}:{PORT}")  # https://... in production
KEYS_FILE = Path(os.getenv("HOTEL_API_KEYS_FILE", Path(__file__).parent / "api_keys.json"))

API_KEY_HEADER = "X-API-Key"
SEARCH_SCOPE = "hotels:search"
BOOK_SCOPE = "hotels:book"
PUBLIC_PATHS = {"/.well-known/agent-card.json"}

# Action-level policy: each skill (action) names the scope it requires.
SKILL_SCOPES = {"search_hotels": SEARCH_SCOPE, "book_hotel": BOOK_SCOPE}

if not KEYS_FILE.exists():
    sys.exit(f"{KEYS_FILE} not found. Run: uv run generate_keys.py")
API_KEYS = json.loads(KEYS_FILE.read_text())


def needs_scope(scope: str):
    return [SecurityRequirement(schemes={"apiKey": StringList(list=[scope])})]


agent_card = AgentCard(
    name="Hotel Agent",
    description="Searches and books hotels.",
    version="1.0.0",
    supported_interfaces=[AgentInterface(url=PUBLIC_URL, protocol_binding="JSONRPC", protocol_version="1.0")],
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    skills=[
        AgentSkill(id="search_hotels", name="Search hotels", description="Hotels in a city.", tags=["hotels"], security_requirements=needs_scope(SEARCH_SCOPE)),
        AgentSkill(
            id="book_hotel",
            name="Book hotel",
            description="Book a hotel. Name this skill in message metadata: {\"skillId\": \"book_hotel\"}.",
            tags=["hotels"],
            security_requirements=needs_scope(BOOK_SCOPE),
        ),
    ],
    security_schemes={"apiKey": SecurityScheme(api_key_security_scheme=APIKeySecurityScheme(location="header", name=API_KEY_HEADER))},
    security_requirements=[SecurityRequirement(schemes={"apiKey": StringList()})],
)


class ApiKeyBackend(AuthenticationBackend):
    """Turns the X-API-Key header into a client name and scopes."""

    async def authenticate(self, conn):
        if conn.url.path in PUBLIC_PATHS:  # the card is public so clients can learn the rules
            return None
        api_key = conn.headers.get(API_KEY_HEADER)
        if not api_key:
            raise AuthenticationError("missing API key")
        entry = API_KEYS.get(hashlib.sha256(api_key.encode()).hexdigest())
        if entry is None:
            raise AuthenticationError("invalid API key")
        return AuthCredentials(entry["scopes"]), SimpleUser(entry["client"])


def unauthorized(conn, error):
    return JSONResponse({"error": str(error)}, status_code=401, headers={"WWW-Authenticate": f'ApiKey header="{API_KEY_HEADER}"'})


def requested_skill(context) -> str | None:
    """The action the client asked for, taken from structured metadata, never from the text."""
    if context.message is None or not context.message.HasField("metadata"):
        return None
    return MessageToDict(context.message.metadata).get("skillId")


class HotelAgentExecutor(AgentExecutor):
    async def execute(self, context, event_queue):
        scopes = context.call_context.state["auth"].scopes
        task = new_task_from_user_message(context.message)
        await event_queue.enqueue_event(task)
        updater = TaskUpdater(event_queue, task.id, task.context_id)

        skill = requested_skill(context)
        if skill not in SKILL_SCOPES:
            reason = new_text_message(
                "Rejected: name the skill in message metadata, e.g. {\"skillId\": \"search_hotels\"}.",
                task_id=task.id,
                context_id=task.context_id,
            )
            await updater.reject(reason)
            return

        needed_scope = SKILL_SCOPES[skill]
        if needed_scope not in scopes:
            reason = new_text_message(f"Not allowed: '{skill}' needs the '{needed_scope}' scope.", task_id=task.id, context_id=task.context_id)
            await updater.reject(reason)  # task state: REJECTED
            return

        await updater.start_work()
        if skill == "book_hotel":
            answer = "Booked: Sakura Inn, Tokyo, 1 night, $150. Booking id: HB-1001."
        else:
            answer = "Tokyo hotels: Sakura Inn ($150/night), Shibuya Pods ($60/night)."
        await updater.add_artifact([new_text_part(answer)])
        await updater.complete()

    async def cancel(self, context, event_queue):
        raise NotImplementedError


handler = DefaultRequestHandler(agent_executor=HotelAgentExecutor(), task_store=InMemoryTaskStore(), agent_card=agent_card)
app = Starlette(routes=create_agent_card_routes(agent_card) + create_jsonrpc_routes(handler, rpc_url="/"))
app.add_middleware(AuthenticationMiddleware, backend=ApiKeyBackend(), on_error=unauthorized)

if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT)
