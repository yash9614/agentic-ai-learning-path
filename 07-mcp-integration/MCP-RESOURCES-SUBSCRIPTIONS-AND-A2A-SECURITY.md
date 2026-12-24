# MCP Prompts, Resources & Subscriptions, A2A Agents, and A2A Authentication

> Distilled from the two newest sessions of the Telusko *Agentic AI Engineering with Python* course repo: `MCP & A2A Connecting Agents to Tools and to Each Other 19-12-2026` (an MCP Notes Server plus three agents talking over A2A) and `AI Evaluation & LangSmith 20-12-2026` (despite the folder name, this session secures an A2A agent with API-key authentication, agent-card security schemes and per-skill scopes). Written as an industry-focused guide: protocol mechanics first, then the production hardening an interviewer expects you to add.

Related: [MCP Server, Client & Support App](MCP-SERVER-CLIENT-AND-SUPPORT-APP.md) · [A2A Protocol and MCP Interoperability](A2A-AND-MCP-INTEROPERABILITY.md) · [Agent Security and Reliability](../06-workflows-and-routing/AGENT-SECURITY-AND-RELIABILITY.md) · [Production Approvals & Deterministic Business Rules](../06-workflows-and-routing/PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md)

---

## 1. The three MCP server primitives: who controls what

MCP servers expose three kinds of capability. The key design question is **who decides when each one is used**:

| Primitive | Decorator (FastMCP) | Controlled by | Typical use | Side effects |
|-----------|--------------------|---------------|-------------|--------------|
| **Tool** | `@mcp.tool` | The **model** (the LLM chooses to call it) | Actions and lookups: `add_note`, `search_tickets` | Allowed, but should be declared (read-only / destructive hints) |
| **Resource** | `@mcp.resource("notes://all")` | The **application / host** (the client or user attaches it as context) | Read-only data: files, DB rows, documents | None — resources are reads |
| **Resource template** | `@mcp.resource("notes://{index}")` | The application, with parameters | One item by ID: `notes://1` | None |
| **Prompt** | `@mcp.prompt` | The **user** (picked from a menu or slash command) | Reusable prompt templates: `explain_topic(topic)`, `quiz_me(topic)` | None |

Industry rule of thumb: if the **model** should decide, make it a tool; if the **host application** should decide what context to load, make it a resource; if the **user** picks a canned workflow, make it a prompt. Keeping resources read-only and putting writes in tools makes permission reviews much simpler.

### Notes Server walkthrough (`MCP_Project/server.py`)

The server keeps two in-memory lists, `notes` and `tasks`, and exposes:

- tools: `add`, `add_note`, `add_task`
- prompts: `explain_topic` ("Explain {topic} to a beginner in 3 short bullet points.") and `quiz_me` ("Ask me 3 short quiz questions about {topic}. Do not give the answers.")
- resources: `notes://all`, `tasks://all`, and the template `notes://{index}`
- subscription handlers registered on the low-level server (the course reached it through the private `mcp._mcp_server`; the trimmed example uses the low-level server directly, see section 12)
- transport: Streamable HTTP on `http://127.0.0.1:8000/mcp`

```python
notes = ["Learn what MCP is", "Build an MCP server"]

@mcp.tool
async def add_note(text: str) -> str:
    """Save a new note."""
    notes.append(text)
    await tell_subscribers("notes://all")   # push an update notification
    return f"Saved {text}"

@mcp.resource("notes://{index}")
def one_note(index: int) -> str:
    """One note, chosen by its position."""
    return notes[index]
```

### Client side (`MCP_Project/client.py`)

The client is a LangChain `MultiServerMCPClient` over `streamable_http` with four demos:

| Demo | What it shows |
|------|---------------|
| `use_tools()` | `await client.get_tools()` → `llm.bind_tools(tools)` → run the tool calls by hand → append `ToolMessage`s → call the LLM again for the final answer (a manual tool loop) |
| `use_prompts()` | `session.list_prompts()`, then `client.get_prompt("notes", "explain_topic", arguments={...})` returns ready-made messages that are sent to the LLM |
| `use_resources()` | `client.get_resources()` lists resources, `session.list_resource_templates()` lists templates, `client.get_resources("notes", uris=["notes://1"])` reads one |
| `subscribe_unsubscribe()` | Subscribes to `notes://all`, watches for update notifications, then unsubscribes |

Open-weight swap: the demos use `ChatOpenAI(model="gpt-4o-mini")`. Replace it with `ChatGroq(model="llama-3.3-70b-versatile", temperature=0)` from `langchain-groq` (free tier, strong tool calling), or serve an open-weight model locally with Ollama / vLLM and use `ChatOllama`. The MCP server and client code does not change.

---

## 2. Resource subscriptions and update notifications

Subscriptions let a client say "tell me when this resource changes" instead of polling.

```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as Notes Server
    C->>S: resources/subscribe {uri: "notes://all"}
    S->>S: subscribers["notes://all"].append(session)
    C->>S: tools/call add_note("Learn subscriptions")
    S->>S: notes.append(...)
    S-->>C: notifications/resources/updated {uri: "notes://all"}
    C->>S: resources/read {uri: "notes://all"}
    S-->>C: fresh contents
    C->>S: resources/unsubscribe {uri: "notes://all"}
```

How the server does it:

1. `@low_level_server.subscribe_resource()` stores `low_level_server.request_context.session` — the **calling client's session** — under the URI.
2. `@low_level_server.unsubscribe_resource()` removes that session.
3. `tell_subscribers(uri)` loops over the stored sessions and calls `await client_session.send_resource_updated(uri)`, which sends `notifications/resources/updated`.
4. On the client, `session_kwargs={"message_handler": on_server_message}` receives server messages; the handler checks `isinstance(message, ServerNotification)` and `isinstance(message.root, ResourceUpdatedNotification)` and prints the URI.

**A notification is only a hint that something changed.** It carries the URI, not the new content, so the client re-reads the resource. This keeps notifications small and avoids pushing data to a client that may not need it.

### Production pitfalls in the demo design

| Pitfall | Why it matters | Production fix |
|---------|----------------|----------------|
| Subscribers stored in a process-local `dict` | With several server replicas, a write handled by replica B never reaches a client subscribed on replica A | Keep subscriptions in shared state or fan out changes through Redis Pub/Sub, Postgres `LISTEN/NOTIFY`, or a message broker |
| In-memory `notes` / `tasks` lists | Data disappears on restart and differs between replicas | Persist in a database |
| Disconnected clients stay in the list | `send_resource_updated` on a dead session raises or silently fails | Remove sessions on disconnect; catch send errors and drop the subscriber |
| Duplicate subscriptions | The same session subscribing twice is notified twice | Store a `set` of sessions per URI |
| `unsubscribe` for a session that never subscribed | `list.remove` raises `ValueError` | Check membership before removing |
| Subscribing to an unknown URI | `subscribers[str(uri)]` raises `KeyError` | Validate the URI and return a JSON-RPC error |
| Chatty resources | Every small change wakes every subscriber | Debounce / coalesce notifications per URI |
| No authorization on subscribe | A client could subscribe to resources it may not read | Apply the same read permission check to `subscribe` as to `read` |

A subtle demo detail worth noticing for debugging practice: the client subscribes only to `notes://all`, then calls `add_task`. The server notifies `tasks://all` subscribers, so the client correctly receives **no** notification — subscriptions are per URI, not per server.

---

## 3. A2A in code: three agents, two frameworks (`A2A_Project/`)

The session runs three agents:

| Agent | Framework inside | Port | Role |
|-------|-----------------|------|------|
| **Weather Agent** | LangGraph ReAct-style graph (`llm` ↔ `tools`) | 9001 | Remote A2A server |
| **Hotel Agent** | CrewAI `Agent` + `Crew` | 9002 | Remote A2A server |
| **Travel Agent** | LangGraph graph whose tools call the other two over A2A | — | A2A client / orchestrator |

The point: **the caller does not know or care which framework runs behind an A2A server.** LangGraph and CrewAI agents look identical over the protocol.

```mermaid
flowchart LR
    U[User question] --> T["Travel Agent<br/>(LangGraph + tools<br/>ask_weather_agent, ask_hotel_agent)"]
    T -->|"1. GET /.well-known/agent-card.json"| W["Weather Agent :9001<br/>(LangGraph inside)"]
    T -->|"2. JSON-RPC message/send"| W
    T -->|"1. GET /.well-known/agent-card.json"| H["Hotel Agent :9002<br/>(CrewAI inside)"]
    T -->|"2. JSON-RPC message/send"| H
    W --> WA[Artifact: weather answer]
    H --> HA[Artifact: hotel list]
    WA --> T
    HA --> T
```

### Server anatomy

Every A2A server in the session has the same four layers:

1. **Agent Card** — identity, `supported_interfaces` (URL, `protocol_binding="JSONRPC"`, `protocol_version="1.0"`), `capabilities` (e.g. `streaming=True`), input/output modes, and `skills`.
2. **AgentExecutor** — your code. `execute(context, event_queue)` reads `context.get_user_input()`, creates a task with `new_task_from_user_message`, enqueues it, wraps it in a `TaskUpdater`, calls `start_work()`, runs the inner agent, attaches the answer with `add_artifact([new_text_part(answer)])`, and calls `complete()`. `cancel()` raises `NotImplementedError` in the demo.
3. **DefaultRequestHandler** — connects the executor, an `InMemoryTaskStore`, and the card.
4. **Starlette app** — `create_agent_card_routes(agent_card) + create_jsonrpc_routes(handler, rpc_url="/")`, served by uvicorn.

Task states seen in the demo: `SUBMITTED` → `WORKING` → `COMPLETED`. The auth project adds `REJECTED`.

### Client anatomy (`travel_agent.py`)

```python
async def send_a2a_message(url, question):
    async with httpx.AsyncClient(timeout=60) as http:
        card = await A2ACardResolver(http, url).get_agent_card()
        client = await create_client(card, ClientConfig(httpx_client=http))
        message = new_text_message(question, role=Role.ROLE_USER)
        answer = ""
        async for event in client.send_message(SendMessageRequest(message=message)):
            if event.HasField("artifact_update"):
                answer = get_artifact_text(event.artifact_update.artifact)
    return answer

@tool
async def ask_weather_agent(question: str) -> str:
    """Ask the Weather Agent a question about the weather in a city."""
    return await send_a2a_message("http://127.0.0.1:9001", question)
```

The remote agents become ordinary LangChain tools, so the orchestrator is a normal tool-calling graph. Its system prompt says: *"You are a travel agent. You don't know the weather or hotels yourself. Always ask the other agents with your tools."* The last demo question ("I'm going to Goa. How is the weather, and where can I stay?") needs both remote agents.

### Production hardening for A2A clients and servers

- **Cache agent cards** with a TTL instead of resolving the card on every tool call; refresh when a call fails with a version or interface error.
- **Use a durable task store** (Postgres/Redis) instead of `InMemoryTaskStore`, which loses task state on restart — a problem for long-running tasks and for clients that poll `tasks/get`.
- **Propagate a trace / correlation ID** across agent hops so one user request can be followed through every remote agent.
- **Set timeouts, retries with backoff, and a circuit breaker** per remote agent; return a clear fallback ("hotel lookup is unavailable") instead of failing the whole request.
- **Treat remote agent output as untrusted input**: a compromised or prompt-injected remote agent can return instructions. Validate, and never let remote output directly trigger privileged tools.
- **Make side-effecting skills idempotent** (send an idempotency key) because retries can duplicate bookings.
- **Implement `cancel()`** for long tasks, or document that cancellation is unsupported.

---

## 4. Securing an A2A agent: API keys, agent-card security schemes, per-skill scopes

The `a2a_auth_project` protects the Hotel Agent. It calls no LLM; it focuses purely on authentication and authorization.

```mermaid
flowchart TD
    REQ[Incoming HTTP request] --> P{"Path is<br/>/.well-known/agent-card.json?"}
    P -->|yes| CARD["Public: return Agent Card<br/>(security schemes + skill scopes)"]
    P -->|no| K{"X-API-Key header present?"}
    K -->|no| E401A["401 missing API key<br/>WWW-Authenticate: ApiKey header=X-API-Key"]
    K -->|yes| H["sha256(key) lookup in api_keys.json"]
    H -->|not found| E401B["401 invalid API key"]
    H -->|found| AUTH["Authenticated: client name + scopes"]
    AUTH --> SK{"metadata.skillId names<br/>a known skill?"}
    SK -->|no| REJ["Task state REJECTED:<br/>name the skill explicitly"]
    SK -->|yes| SC{"Caller has the scope<br/>that skill requires?"}
    SC -->|no| REJ2["Task state REJECTED:<br/>Not allowed: needs hotels:book"]
    SC -->|yes| OK["WORKING → artifact → COMPLETED"]
```

### 4.1 Declaring security on the Agent Card

```python
security_schemes={
    "apiKey": SecurityScheme(api_key_security_scheme=APIKeySecurityScheme(location="header", name="X-API-Key"))
},
security_requirements=[SecurityRequirement(schemes={"apiKey": StringList()})],
```

- `security_schemes` only **describes** a way to authenticate (an API key in the `X-API-Key` header).
- `security_requirements` makes it **required** for calls.
- Each `AgentSkill` can add its own `security_requirements` naming the scope it needs: `search_hotels` → `hotels:search`, `book_hotel` → `hotels:book`.

A client reads the public card first, finds the header name from the scheme, and learns which scope each skill needs — before it has a key.

### 4.2 Authentication: hashed key lookup

```python
class ApiKeyBackend(AuthenticationBackend):
    async def authenticate(self, conn):
        if conn.url.path in PUBLIC_PATHS:       # the card stays public
            return None
        api_key = conn.headers.get("X-API-Key")
        if not api_key:
            raise AuthenticationError("missing API key")
        entry = API_KEYS.get(hashlib.sha256(api_key.encode()).hexdigest())
        if entry is None:
            raise AuthenticationError("invalid API key")
        return AuthCredentials(entry["scopes"]), SimpleUser(entry["client"])
```

The key file stores **only SHA-256 hashes** mapped to a client name and scopes. SHA-256 is acceptable here because API keys are long random tokens. It is **not** how password storage works: passwords are low-entropy, so they need a slow, salted password hash such as bcrypt or argon2.

| Client | Scopes |
|--------|--------|
| `travel-reader` | `hotels:search` |
| `travel-booker` | `hotels:search`, `hotels:book` |

Failed authentication returns **HTTP 401** with `WWW-Authenticate: ApiKey header="X-API-Key"`.

### 4.3 Authorization: scopes checked inside the executor

```python
# Action-level authorization (examples/course-a2a-auth-project/hotel_agent.py).
# The client names the skill in message metadata; the text is never used to decide permissions.
SKILL_SCOPES = {"search_hotels": "hotels:search", "book_hotel": "hotels:book"}

scopes = context.call_context.state["auth"].scopes
skill = MessageToDict(context.message.metadata).get("skillId") if context.message.HasField("metadata") else None

if skill not in SKILL_SCOPES:
    await updater.reject(new_text_message("Rejected: name the skill in message metadata.", ...))
    return
if SKILL_SCOPES[skill] not in scopes:
    reason = new_text_message(f"Not allowed: '{skill}' needs the '{SKILL_SCOPES[skill]}' scope.", ...)
    await updater.reject(reason)   # task state: REJECTED
    return
```

**Why not read the message text?** The course version chose the scope with `question.strip().lower().startswith("book")`. Running it with the reader key (scope `hotels:search` only) and the message "please book Sakura Inn for 1 night" did **not** trigger the booking check: the text does not start with "book", so the request was handled as a search and completed. In this demo the search branch only returns a list, but the same pattern in front of a real booking action would let a reader reach it by rewording. Permissions must be tied to the **action** being requested (an explicit skill ID, checked again inside the function that performs the side effect), never inferred from free text. `examples/course-a2a-auth-project/test_offline.py` sends the "please book" message with `skillId: book_hotel` and asserts `REJECTED`.

**Authentication vs authorization in A2A:** a missing or wrong key is rejected at the HTTP layer (401) before any task exists. A valid key without the required scope is accepted as a caller, but the **task** ends in `REJECTED`. In HTTP terms this is the 401 (who are you?) vs 403 (you may not do this) distinction, expressed through task state.

### 4.4 Client demo (`travel_agent.py` in the auth project)

The client reads the card, finds the header-based API-key scheme, and sends five calls:

| Call | Expected outcome |
|------|------------------|
| No key | 401 `missing API key` |
| Wrong key | 401 `invalid API key` |
| Reader key, search | answered |
| Reader key, booking (the course client mislabelled a booker-key call as "reader") | `REJECTED` |
| Booker key, booking | answered |

### 4.5 Production hardening checklist for A2A / agent API security

| Area | Demo | Production practice |
|------|------|---------------------|
| Transport | `http://127.0.0.1` | HTTPS only; API keys in headers are exposed on plain HTTP |
| Key storage | SHA-256 of random keys in a JSON file | Fine for **high-entropy random** keys; for low-entropy secrets use a slow salted hash. Store in a secrets manager / DB with `created_at`, `expires_at`, `revoked`, `last_used_at` |
| Key handling in code | Demo keys hardcoded in the client | Load from environment / secret store; never commit; never log the key (the demo does print only labels — keep it that way) |
| Key rotation | None | Support overlapping old + new keys during rotation; revoke instantly |
| Choosing the skill | "Message starts with `book`" | Fragile: "Can you book…", "please reserve" or "Book?" with other casing/prefixes can be misclassified, and a booking misread as a search would only need `hotels:search`. Route by an explicit skill ID / structured request, and enforce the scope at the **action** (the booking function), not only on the text |
| Authorization point | Executor checks scopes | Also enforce scopes in the tool / service that performs the side effect (defense in depth) |
| Brute force | None | Rate-limit failed auth attempts per IP / client; alert on spikes |
| Stronger identity | Static API keys | OAuth 2.0 client credentials, signed JWTs, or mutual TLS for service-to-agent calls; short-lived tokens |
| Agent Card trust | Unsigned card | Sign cards (JWS) so clients can verify the card was not tampered with in transit or via DNS hijack |
| Audit | Client name available | Log client, skill, scope decision, task ID — never the key |
| Delegation | Caller key only | Record on whose behalf the calling agent acts (end-user identity) for audit and per-user authorization |

---

## 5. MCP vs A2A: choosing the right connection

| Question | Prefer MCP | Prefer A2A |
|----------|-----------|------------|
| What is on the other side? | A tool, data source or prompt with a fixed schema | An autonomous agent that plans and may call its own tools |
| Who runs it? | Your team or a tool vendor | Another team, vendor, or framework |
| Interaction length | Short request/response | Potentially long-running task with states and artifacts |
| Discovery | `tools/list`, `resources/list`, `prompts/list` | Agent Card at `/.well-known/agent-card.json` |
| Change notifications | Resource subscriptions (`notifications/resources/updated`) | Task status updates (stream, poll, push) |
| Security unit | Token scopes per server / tool allow-lists | Card security schemes + per-skill scopes |

They combine naturally: an A2A server can use MCP tools internally, and an orchestrator can call MCP tools and remote A2A agents side by side.

---

## 6. Observability and evaluation for multi-agent / MCP systems

Even though the 20-12-2026 folder is named for evaluation, the code covers A2A security. The evaluation practices below are the industry baseline to pair with it:

- **Trace every hop**: user request → orchestrator LLM → tool call → A2A client → remote executor → inner agent → tools. Use OpenTelemetry-based tracing; LangSmith, Langfuse (open source, self-hostable) and Arize Phoenix all support tracing agent runs.
- **Tag traces** with `client`, `skill`, `task_id`, `scope decision` and a correlation ID.
- **Track security metrics**: 401 rate, `REJECTED` task rate per client, auth failures per minute.
- **Evaluate the orchestrator** on a golden set: did it call the right remote agent(s), did it combine both answers for multi-part questions, did it avoid calling agents it did not need (cost)?
- **Evaluate tool selection and argument correctness** for MCP tools, and check that notifications lead to fresh reads.
- **Contract tests**: assert the Agent Card schema, the 401 responses, and the `REJECTED` path in CI.

---

## 7. Practice

- [ ] Build a FastMCP server with one tool, one resource, one resource template and one prompt; call each from a client.
- [ ] Add subscribe/unsubscribe handlers and push `notifications/resources/updated` when a tool changes a resource.
- [ ] Wrap a LangGraph agent and a CrewAI agent as A2A servers and call both from an orchestrator through tools.
- [ ] Add API-key authentication with hashed keys, keep the card public, and enforce per-skill scopes with `REJECTED`.
- [ ] Replace text-prefix skill detection with an explicit skill ID and enforce the scope at the booking action.
- [ ] Swap the proprietary chat model for Groq `llama-3.3-70b-versatile`.

## 8. Interview questions

See [Part I of the debugging scenarios](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-i--mcp-prompts-resources--subscriptions-a2a-agents-a2a-authentication--production-approvals) for answered questions Q163 onward and Spot-the-Bug scenarios S98 onward.

---

## 9. Code lab: runnable examples

Runnable versions live in [`examples/production-patterns/`](../examples/production-patterns/README.md). They use the official MCP SDK's built-in FastMCP (`mcp.server.fastmcp`) and `a2a-sdk` 1.x, and read every key from environment variables.

### 9.1 MCP server: tool, prompt, resource, template and subscriptions

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Notes Server")
notes: list[str] = ["Learn what MCP is", "Build an MCP server"]

low_level_server = mcp._mcp_server          # private attribute: pin the SDK version
subscribers: dict[str, set] = {"notes://all": set()}   # set => idempotent subscribe

@low_level_server.subscribe_resource()
async def on_subscribe(uri) -> None:
    if str(uri) not in subscribers:
        raise ValueError(f"Unknown resource: {uri}")
    subscribers[str(uri)].add(low_level_server.request_context.session)

@low_level_server.unsubscribe_resource()
async def on_unsubscribe(uri) -> None:
    subscribers.get(str(uri), set()).discard(low_level_server.request_context.session)

async def tell_subscribers(uri: str) -> None:
    for session in list(subscribers.get(uri, set())):
        try:
            await session.send_resource_updated(uri)   # sends notifications/resources/updated
        except Exception:
            subscribers[uri].discard(session)          # drop disconnected clients

@mcp.tool()
async def add_note(text: str) -> str:
    """Save a new note."""
    notes.append(text)
    await tell_subscribers("notes://all")
    return f"Saved {text}"

@mcp.prompt()
def explain_topic(topic: str) -> str:
    """A prompt that asks the LLM to explain a topic simply."""
    return f"Explain {topic} to a beginner in 3 short bullet points."

@mcp.resource("notes://all")
def all_notes() -> str:
    """All saved notes."""
    return "\n".join(notes)

@mcp.resource("notes://{index}")
def one_note(index: int) -> str:
    """One note, chosen by its position."""
    if not 0 <= index < len(notes):
        raise ValueError(f"No note at index {index}")
    return notes[index]

if __name__ == "__main__":
    mcp.run(transport="streamable-http")     # http://127.0.0.1:8000/mcp
```

Full file: [`mcp_notes_server.py`](../examples/production-patterns/mcp_notes_server.py).

### 9.2 MCP client: list, read and subscribe (no LLM needed)

```python
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from mcp.types import ResourceUpdatedNotification, ServerNotification

async def on_message(message) -> None:
    if isinstance(message, ServerNotification) and isinstance(message.root, ResourceUpdatedNotification):
        print("updated:", message.root.params.uri)   # only the URI; re-read to get content

async def main() -> None:
    async with streamablehttp_client("http://127.0.0.1:8000/mcp") as (read, write, _):
        async with ClientSession(read, write, message_handler=on_message) as session:
            await session.initialize()
            print([p.name for p in (await session.list_prompts()).prompts])
            print([t.uriTemplate for t in (await session.list_resource_templates()).resourceTemplates])
            print((await session.read_resource("notes://1")).contents[0].text)

            await session.subscribe_resource("notes://all")
            await session.call_tool("add_note", {"text": "Learn subscriptions"})
            await asyncio.sleep(1)
            await session.unsubscribe_resource("notes://all")

asyncio.run(main())
```

Full file: [`mcp_notes_client.py`](../examples/production-patterns/mcp_notes_client.py). Verified output: subscribing to `notes://all`, then calling `add_note` and `add_task`, delivers exactly one notification (`notes://all`); the new task is visible only when the client reads `tasks://all`.

### 9.3 Letting an open-weight model use the MCP tools

```python
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent

client = MultiServerMCPClient({
    "notes": {"transport": "streamable_http", "url": "http://127.0.0.1:8000/mcp"},
})
async def main():
    tools = await client.get_tools()                 # MCP tools become LangChain tools
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)   # free-tier open-weight model
    agent = create_agent(llm, tools)
    result = await agent.ainvoke({"messages": [{"role": "user", "content": "Save a note: read MCP docs"}]})
    print(result["messages"][-1].content)

# import asyncio; asyncio.run(main())
```

### 9.4 A2A server with API-key authentication and per-skill scopes

```python
import hashlib, os
from starlette.authentication import (AuthCredentials, AuthenticationBackend,
                                      AuthenticationError, SimpleUser)

API_KEY_HEADER, SEARCH_SCOPE, BOOK_SCOPE = "X-API-Key", "hotels:search", "hotels:book"
PUBLIC_PATHS = {"/.well-known/agent-card.json"}

def sha256(v: str) -> str:
    return hashlib.sha256(v.encode()).hexdigest()

# Store hashes only; demo keys come from the environment, production keys from a secrets manager.
API_KEYS = {}
if reader := os.getenv("HOTEL_READER_KEY"):
    API_KEYS[sha256(reader)] = {"client": "travel-reader", "scopes": [SEARCH_SCOPE]}
if booker := os.getenv("HOTEL_BOOKER_KEY"):
    API_KEYS[sha256(booker)] = {"client": "travel-booker", "scopes": [SEARCH_SCOPE, BOOK_SCOPE]}

class ApiKeyBackend(AuthenticationBackend):
    async def authenticate(self, conn):
        if conn.url.path in PUBLIC_PATHS:
            return None                                   # card stays public
        api_key = conn.headers.get(API_KEY_HEADER)
        if not api_key:
            raise AuthenticationError("missing API key")
        entry = API_KEYS.get(sha256(api_key))
        if entry is None:
            raise AuthenticationError("invalid API key")
        return AuthCredentials(entry["scopes"]), SimpleUser(entry["client"])
```

Authorization inside the executor, using an explicit skill from a structured request instead of a text prefix:

```python
async def execute(self, context, event_queue):
    task = new_task_from_user_message(context.message)
    await event_queue.enqueue_event(task)
    updater = TaskUpdater(event_queue, task.id, task.context_id)

    scopes = set(context.call_context.state["auth"].scopes)
    skill = requested_skill(context)                     # "book_hotel" or "search_hotels"
    needed = BOOK_SCOPE if skill == "book_hotel" else SEARCH_SCOPE

    if needed not in scopes:
        reason = new_text_message(f"Not allowed: this needs the '{needed}' scope.",
                                  task_id=task.id, context_id=task.context_id)
        await updater.reject(reason)                     # REJECTED, not an exception
        return

    await updater.start_work()
    answer = book(context) if skill == "book_hotel" else search(context)
    await updater.add_artifact([new_text_part(answer)])
    await updater.complete()
```

Full files: [`a2a_hotel_agent_server.py`](../examples/production-patterns/a2a_hotel_agent_server.py) and [`a2a_hotel_agent_client.py`](../examples/production-patterns/a2a_hotel_agent_client.py). Verified outcomes: no key → HTTP 401, wrong key → HTTP 401, reader searches → `COMPLETED`, reader books → `TASK_STATE_REJECTED` with the missing scope named, booker books → `COMPLETED`.

## 10. Key takeaways

- Pick the MCP primitive by **who decides**: model → tool, application → resource, user → prompt.
- A resource-updated notification is a **hint** carrying only the URI; the client re-reads.
- Keep subscriber collections idempotent, drop dead sessions, and share them across replicas.
- A2A wraps an existing agent; the caller never sees the framework or model inside.
- Authentication (401, middleware) and authorization (`REJECTED`, executor) fail in different places with different signals.
- Store key hashes, keep the Agent Card public, and authorize on an explicit operation, not on message wording.

## 11. Common mistakes

- Treating resources as tools (or the reverse) and putting writes behind resource reads.
- Expecting notifications for URIs the client did not subscribe to.
- Putting the Agent Card behind authentication, so clients cannot discover the rules.
- Returning a 500 or raising when a scope is missing, instead of rejecting the task clearly.
- Hard-coding demo API keys in client code or committing `api_keys.json` with real keys.

---

## 12. Course code, transports and the MCP features the session did not cover

Runnable course code: [`examples/course-mcp-project/`](../examples/course-mcp-project/README.md) (trimmed `MCP_Project`, pinned `mcp==1.30.0`, `uv.lock`). Offline test: `uv run test_offline.py` (18/18 checks over Streamable HTTP and stdio).

### 12.1 Diagram: MCP primitives

```mermaid
flowchart LR
    subgraph Host["MCP host / client application"]
        U["User picks a prompt"]
        A["Application decides<br/>what context to load"]
        M["Model decides<br/>which action to call"]
    end
    subgraph Server["MCP server (Notes Server)"]
        P["Prompts<br/>explain_topic, quiz_me<br/>(prompts/list, prompts/get)"]
        R["Resources<br/>notes://all, tasks://all<br/>(resources/list, resources/read)"]
        T["Resource template<br/>notes://{index}"]
        TL["Tools<br/>add, add_note, add_task<br/>(tools/list, tools/call)"]
        S["Subscriptions<br/>resources/subscribe"]
    end
    U --> P
    A --> R
    A --> T
    M --> TL
    TL -->|add_note changes notes://all| S
    S -->|notifications/resources/updated| A
```

### 12.2 Diagram: subscription sequence

```mermaid
sequenceDiagram
    participant C as Client session
    participant S as Notes Server
    C->>S: resources/subscribe {uri: notes://all}
    S-->>C: empty result (session stored for notes://all)
    C->>S: tools/call add_note("Learn subscriptions")
    S->>S: notes.append(...)
    S-->>C: notifications/resources/updated {uri: notes://all}
    C->>S: resources/read notes://all
    S-->>C: new notes text
    C->>S: tools/call add_task("...")
    Note over S: tasks://all changed, but this client<br/>only subscribed to notes://all: no notification
    C->>S: resources/unsubscribe {uri: notes://all}
    C->>S: tools/call add_note("After unsubscribe")
    Note over C,S: no notification arrives
```

### 12.3 Why subscriptions need the low-level server

FastMCP (both the standalone `fastmcp` 3.x package used in the course and the SDK's `mcp.server.fastmcp`) offers decorators for tools, prompts and resources, but **none for `resources/subscribe` / `resources/unsubscribe`**. The course therefore reached the wrapped low-level server through the private attribute `mcp._mcp_server`. Private attributes are not part of the public API and can be renamed or removed on upgrade.

The trimmed example avoids the private attribute by building the server on `mcp.server.lowlevel.Server` directly, which exposes the handlers publicly:

```python
from mcp.server.lowlevel import Server

server = Server("Notes Server", version="1.0.0")
subscribers: dict[str, set] = {"notes://all": set(), "tasks://all": set()}

@server.subscribe_resource()
async def on_subscribe(uri) -> None:
    subscribers[str(uri)].add(server.request_context.session)

@server.unsubscribe_resource()
async def on_unsubscribe(uri) -> None:
    subscribers.get(str(uri), set()).discard(server.request_context.session)
```

The trade-off is that the low-level server needs explicit `list_tools`, `call_tool`, `list_resources`, `read_resource`, `list_prompts` and `get_prompt` handlers instead of decorators on functions. One more detail found while testing: in `mcp` 1.30.0 the default capability builder reports `resources.subscribe: false` even when subscribe handlers exist, so the example overrides `get_capabilities` to advertise `subscribe: true`.

### 12.4 stdio vs Streamable HTTP

| | stdio | Streamable HTTP |
|---|---|---|
| How it connects | The client launches the server as a subprocess and exchanges newline-delimited JSON-RPC over stdin/stdout | The client sends JSON-RPC over HTTP POST to one endpoint (e.g. `/mcp`); responses may be JSON or an SSE stream |
| Who runs the server | The client, locally | Anyone, locally or remotely; many clients can share one server |
| Credentials | From the environment of the subprocess | OAuth 2.1 bearer tokens (see 12.6) or API keys |
| Logging | Server logs must go to stderr, never stdout (stdout carries protocol messages) | Normal server logs |
| Typical use | IDE integrations, desktop apps, local dev tools | Shared or remote servers, multi-user backends |

`examples/course-mcp-project/server.py` supports both: `uv run server.py` (HTTP) and `uv run server.py --stdio`; `uv run client.py --stdio` makes the client launch the server itself.

### 12.5 Client features: sampling, roots, elicitation

These are features the **client** offers to the **server** (the reverse direction of tools):

| Feature | What it does | Status in spec 2026-07-28 |
|---|---|---|
| **Sampling** | The server asks the client's model for a completion (`sampling/createMessage`), so the server needs no model API key of its own; the client keeps control of model choice and can ask the user to approve | Deprecated; new implementations should call model providers directly |
| **Roots** | The client tells the server which directories or files are relevant (`roots/list`); informational, not an access-control boundary | Deprecated; pass paths as tool parameters, resource URIs or configuration instead |
| **Elicitation** | The server asks the user for more information through the client: **form mode** (structured input validated by a JSON schema) or **URL mode** (send the user to an external page for sensitive input). Servers must not ask for passwords or API keys in form mode | Current |

Protocol version note: `mcp` 1.30.0 (pinned in the example) speaks protocol version `2025-11-25`, where subscriptions use `resources/subscribe` and sessions use the `initialize` handshake. Spec revision **2026-07-28** made MCP stateless, replaced `resources/subscribe` with a `subscriptions/listen` stream, and replaced server-initiated requests (sampling, roots, elicitation) with multi round-trip requests. Check which protocol version your SDK implements before copying subscription code.

### 12.6 MCP authorization (OAuth)

MCP authorization is optional and defined for **HTTP-based transports**; stdio servers should take credentials from their environment instead. It is based on OAuth 2.1:

1. The client calls the MCP server without a token and gets **401** with a `WWW-Authenticate` header pointing to the protected resource metadata.
2. The client reads the **Protected Resource Metadata** (RFC 9728) to find the authorization server, then the authorization server metadata (RFC 8414 / OpenID Connect discovery).
3. The client obtains a token (authorization code flow with PKCE for user-delegated access; client registration via Client ID Metadata Documents or dynamic registration).
4. The client sends `Authorization: Bearer <token>` on each request. The token must be issued **for this MCP server** (resource indicators, RFC 8707); the server must reject tokens meant for another audience and must not pass client tokens through to upstream APIs.

This is the same authentication-vs-authorization split as in the A2A auth example: a missing or invalid token fails at the HTTP layer (401), while a valid token without the needed scope is refused for that operation (403).
