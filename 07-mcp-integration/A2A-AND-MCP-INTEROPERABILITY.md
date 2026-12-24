# A2A Protocol and MCP Interoperability

**Agent-to-Agent (A2A)** is the open protocol for agents to discover other independent agents, delegate tasks to them, and receive results. It complements **MCP**, which connects an agent to tools, data and prompts.

Based on the Telusko sessions *MCP & A2A* (19 Dec 2026, `A2A_Project`) and *AI Evaluation & LangSmith* (20 Dec 2026, `a2a_auth_project`), and on the runnable, trimmed versions in [`examples/course-a2a-project/`](../examples/course-a2a-project/README.md) and [`examples/course-a2a-auth-project/`](../examples/course-a2a-auth-project/README.md). Session notes: [Part 33](notes/TELUSKO-Part-33-MCP-Prompts-Resources-Subscriptions-A2A.md), [Part 34](notes/TELUSKO-Part-34-A2A-Auth-and-LangSmith.md). Security details: [MCP Resources, Subscriptions & A2A Security](MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md#4-securing-an-a2a-agent-api-keys-agent-card-security-schemes-per-skill-scopes).

> **Scope:** one A2A guide and one A2A demo are enough for most roles. Learn the ideas (agent card, task states, authentication vs authorization) well; a junior application role rarely needs to build A2A infrastructure.

## 1. MCP vs A2A: whose model does the thinking?

| Aspect | MCP | A2A |
|--------|-----|-----|
| Connects | Agent to tools / data / prompts | Agent to another agent |
| Other side | A tool with a fixed schema; **the caller's model** decides and reasons | An autonomous agent that runs **its own model** and tools |
| Discovery | `tools/list`, `resources/list`, `prompts/list` | Agent Card at `/.well-known/agent-card.json` |
| Interaction | Short request/response | Task with a lifecycle and artifacts |
| Typical use | "Search the database", "add a note" | "Plan this trip", "review this claim" |

Rule of thumb: if the remote side is a function, use MCP (or a plain tool). If it is an agent owned by another team or vendor that you cannot or should not run in-process, A2A gives you a standard way to talk to it.

### Trade-offs of A2A

- **Extra LLM hop:** every delegated request runs another model inside the remote agent, on top of the orchestrator's own calls.
- **Cost and latency:** more tokens and a network round trip per delegation; retries multiply both.
- **Harder debugging:** the remote agent's reasoning is opaque. You see task states and artifacts, not its intermediate steps, unless both sides share tracing.
- **More surface to secure:** public cards, credentials, scopes and cross-team trust.
- **When it pays off:** independent agents across teams, vendors or frameworks. Inside one codebase, a LangGraph subgraph or supervisor is usually simpler.

## 2. The course demo: three agents, two frameworks

```
User -> Travel Agent (LangGraph)
          |-- A2A --> Weather Agent (LangGraph, port 9001)
          +-- A2A --> Hotel Agent   (CrewAI,   port 9002)
```

- Each server wraps its agent in an `AgentExecutor` whose `execute()` creates a task, marks it working, runs the inner agent, adds an artifact and completes the task.
- The Travel Agent's tools `ask_weather_agent` and `ask_hotel_agent` resolve the remote card with `A2ACardResolver`, then send a message through `create_client(...)`.
- Because both remote agents speak A2A, the caller cannot tell that one is LangGraph and the other CrewAI.

The trimmed example defaults to an open-weight model on Groq (`GROQ_API_KEY`), allows OpenAI, and has an **offline mode** without keys in which each server calls its own tool directly. `uv run test_offline.py` checks card discovery and that tasks end `COMPLETED` (5/5).

Pinned SDK: `a2a-sdk==1.4.1`. The 1.x API (`a2a.server.routes`, `create_client`, protobuf messages) differs from older 0.x tutorials, so keep the version pinned.

## 3. Diagram: discovery and task states

```mermaid
sequenceDiagram
    participant T as Travel Agent (client)
    participant W as Weather Agent (server)
    T->>W: GET /.well-known/agent-card.json
    W-->>T: Agent Card (name, URL, skills, capabilities)
    T->>W: JSON-RPC SendMessage("Weather in Paris?")
    W-->>T: Task SUBMITTED
    W-->>T: status WORKING
    W->>W: run inner agent (own model + tools)
    W-->>T: artifact (answer text)
    W-->>T: status COMPLETED
    Note over W: on missing scope: REJECTED<br/>on exception: FAILED<br/>on cancel: CANCELED
```

Task states in `a2a-sdk` 1.4.1 (`TaskState`): `SUBMITTED`, `WORKING`, `COMPLETED`, `FAILED`, `CANCELED`, `REJECTED`, `INPUT_REQUIRED`, `AUTH_REQUIRED` (plus `UNSPECIFIED`). `INPUT_REQUIRED` means the remote agent needs more information from the caller; `AUTH_REQUIRED` means it needs additional credentials, for example to call a third-party service on the user's behalf.

## 4. Agent Card

A JSON document describing the agent's name, description, version, supported interfaces (URL, binding, protocol version), capabilities (for example streaming), skills, and security schemes. Clients read it before sending anything. It is **public** on purpose: a client must be able to learn where the agent is, what it can do and how to authenticate *before* it has credentials. Keep secrets and internal details out of it.

## 5. Securing an A2A agent (summary)

| Concern | Mechanism | Failure signal |
|---|---|---|
| **Authentication**: who is calling? | API key in `X-API-Key`, SHA-256 hashed and looked up in middleware | HTTP **401** before any task exists |
| **Authorization**: may this caller do this action? | Scope required by the requested **skill**, checked in the executor | Task ends **REJECTED** |

- **Reject, don't fail.** A refusal for missing permission is a normal, expected outcome, so the task ends `REJECTED` with a reason. `FAILED` means something went wrong. Another agent can act on a clear rejection (ask for access, choose another skill) but cannot do much with an error.
- **Authorize the action, not the text.** The course checked `question.startswith("book")`; "please book ..." slipped past it. The trimmed example requires the client to name the skill in message metadata (`skillId`) and maps the skill to its scope.
- **Hashing.** SHA-256 is fine for long random API keys; passwords need a slow salted hash such as bcrypt or argon2.
- **Keys.** Generate demo keys locally (`generate_keys.py`) and read them from environment variables; never commit them.

### Diagram: 401 in middleware vs REJECTED in the executor

```mermaid
flowchart TD
    REQ["Incoming JSON-RPC request"] --> CARD{"Path is the agent card?"}
    CARD -->|yes| PUB["200: public Agent Card"]
    CARD -->|no| KEY{"X-API-Key present and hash known?"}
    KEY -->|no| E401["HTTP 401 Unauthorized<br/>(authentication failed in middleware,<br/>no task created)"]
    KEY -->|yes| TASK["Task SUBMITTED"]
    TASK --> SKILL{"metadata.skillId known?"}
    SKILL -->|no| REJ["Task REJECTED"]
    SKILL -->|yes| SCOPE{"Caller scopes include<br/>the skill's required scope?"}
    SCOPE -->|no| REJ
    SCOPE -->|yes| WORK["WORKING -> artifact -> COMPLETED"]
```

Verified with `examples/course-a2a-auth-project/test_offline.py` (9/9): missing and wrong keys give 401; reader key + `book_hotel`, including the "please book" bypass attempt, gives `REJECTED`; booker key + `book_hotel` gives `COMPLETED`.

## 6. Practical patterns (Google ADK style)

- `to_a2a(agent)` wraps an agent as an A2A server and generates its card.
- `RemoteA2aAgent(card_url)` lets an orchestrator call a remote A2A agent like a tool.
- A specialist agent can use MCP tools internally while being reachable over A2A.

## 7. Interview angles

- MCP vs A2A, including the extra LLM hop and debugging cost.
- Why the agent card is public.
- Authentication vs authorization; 401 vs `REJECTED`; why reject rather than fail.
- Why permissions must not be inferred from message text.

Short answers: [Part M of the debugging scenarios](../08-projects-and-interview/DEBUGGING-SCENARIOS.md).
