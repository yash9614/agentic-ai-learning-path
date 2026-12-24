"""A2A Hotel Agent secured with an API key and per-skill scopes.

Authentication (who are you?) happens in Starlette's AuthenticationMiddleware:
the X-API-Key header is SHA-256 hashed and looked up. Authorization (what may
you do?) happens in the executor, which rejects tasks whose caller lacks the
required scope.

Demo keys are read from environment variables, never hard-coded:
  export HOTEL_READER_KEY=...   # gets hotels:search
  export HOTEL_BOOKER_KEY=...   # gets hotels:search and hotels:book
Run:  python a2a_hotel_agent_server.py   -> http://127.0.0.1:9002
"""
import hashlib
import os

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

HOST, PORT = "127.0.0.1", int(os.getenv("HOTEL_PORT", "9002"))
PUBLIC_URL = os.getenv("HOTEL_PUBLIC_URL", f"http://{HOST}:{PORT}")
API_KEY_HEADER = "X-API-Key"
SEARCH_SCOPE, BOOK_SCOPE = "hotels:search", "hotels:book"
PUBLIC_PATHS = {"/.well-known/agent-card.json"}


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def load_keys() -> dict[str, dict]:
    """Map SHA-256(key) -> client + scopes. Production: database or secrets manager."""
    keys: dict[str, dict] = {}
    if reader := os.getenv("HOTEL_READER_KEY"):
        keys[sha256(reader)] = {"client": "travel-reader", "scopes": [SEARCH_SCOPE]}
    if booker := os.getenv("HOTEL_BOOKER_KEY"):
        keys[sha256(booker)] = {"client": "travel-booker", "scopes": [SEARCH_SCOPE, BOOK_SCOPE]}
    return keys


API_KEYS = load_keys()


def needs_scope(scope: str):
    return [SecurityRequirement(schemes={"apiKey": StringList(list=[scope])})]


agent_card = AgentCard(
    name="Hotel Agent",
    description="Searches and books hotels.",
    version="1.0.0",
    supported_interfaces=[AgentInterface(url=PUBLIC_URL, protocol_binding="JSONRPC", protocol_version="1.0")],
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text/plain", "application/json"],
    default_output_modes=["text/plain"],
    skills=[
        AgentSkill(id="search_hotels", name="Search hotels", description="Hotels in a city.",
                   tags=["hotels"], security_requirements=needs_scope(SEARCH_SCOPE)),
        AgentSkill(id="book_hotel", name="Book hotel",
                   description='Book a hotel. Send JSON {"skill": "book_hotel", "hotel": ..., "city": ...}.',
                   tags=["hotels"], security_requirements=needs_scope(BOOK_SCOPE)),
    ],
    # Describes HOW to authenticate: an API key in the X-API-Key header.
    security_schemes={"apiKey": SecurityScheme(
        api_key_security_scheme=APIKeySecurityScheme(location="header", name=API_KEY_HEADER))},
    # Makes authentication REQUIRED for every call.
    security_requirements=[SecurityRequirement(schemes={"apiKey": StringList()})],
)


class ApiKeyBackend(AuthenticationBackend):
    async def authenticate(self, conn):
        if conn.url.path in PUBLIC_PATHS:
            return None  # the card must stay public so callers can discover the rules
        api_key = conn.headers.get(API_KEY_HEADER)
        if not api_key:
            raise AuthenticationError("missing API key")
        entry = API_KEYS.get(sha256(api_key))
        if entry is None:
            raise AuthenticationError("invalid API key")
        return AuthCredentials(entry["scopes"]), SimpleUser(entry["client"])


def unauthorized(conn, error):
    return JSONResponse({"error": str(error)}, status_code=401,
                        headers={"WWW-Authenticate": f'ApiKey header="{API_KEY_HEADER}"'})


def requested_skill(context) -> str:
    """Prefer an explicit skill in a structured request over guessing from text.

    A JSON data part {"skill": "book_hotel", ...} names the skill. Plain text
    falls back to search, so a booking can never be triggered by wording alone.
    """
    for part in context.message.parts:
        if part.HasField("data"):
            from google.protobuf.json_format import MessageToDict
            data = MessageToDict(part.data)
            if isinstance(data, dict) and data.get("skill") in {"book_hotel", "search_hotels"}:
                return data["skill"]
    return "search_hotels"


class HotelAgentExecutor(AgentExecutor):
    async def execute(self, context, event_queue):
        task = new_task_from_user_message(context.message)
        await event_queue.enqueue_event(task)
        updater = TaskUpdater(event_queue, task.id, task.context_id)

        scopes = set(context.call_context.state["auth"].scopes)
        skill = requested_skill(context)
        needed = BOOK_SCOPE if skill == "book_hotel" else SEARCH_SCOPE

        if needed not in scopes:
            reason = new_text_message(f"Not allowed: this needs the '{needed}' scope.",
                                      task_id=task.id, context_id=task.context_id)
            await updater.reject(reason)  # REJECTED, a clear answer another agent can act on
            return

        await updater.start_work()
        if skill == "book_hotel":
            answer = "Booked: Sakura Inn, Tokyo, 1 night. Booking id: HB-1001."
        else:
            answer = "Tokyo hotels: Sakura Inn ($150/night), Shibuya Pods ($60/night)."
        await updater.add_artifact([new_text_part(answer)])
        await updater.complete()

    async def cancel(self, context, event_queue):
        raise NotImplementedError  # short tasks; implement for long-running work


handler = DefaultRequestHandler(agent_executor=HotelAgentExecutor(),
                                task_store=InMemoryTaskStore(), agent_card=agent_card)
app = Starlette(routes=create_agent_card_routes(agent_card) + create_jsonrpc_routes(handler, rpc_url="/"))
app.add_middleware(AuthenticationMiddleware, backend=ApiKeyBackend(), on_error=unauthorized)

if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT)
