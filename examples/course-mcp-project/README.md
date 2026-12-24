# Course MCP Project (trimmed, runnable)

A cleaned-up version of the course `MCP_Project` (Telusko session *MCP & A2A*, 19 Dec 2026): a Notes Server that exposes **tools**, **prompts**, **resources**, a **resource template** and **resource subscriptions**, plus a `langchain-mcp-adapters` client.

## What changed from the course code

| Course version | This version | Why |
|---|---|---|
| FastMCP server; subscription handlers registered through the private `mcp._mcp_server` | Built directly on the low-level `mcp.server.lowlevel.Server`, whose `subscribe_resource()` / `unsubscribe_resource()` are public | FastMCP has no public subscription API; a private attribute can break on upgrade |
| Server did not advertise `resources.subscribe` | Advertises `resources.subscribe: true` | Clients can discover that subscriptions are supported |
| Subscriber lists, `list.remove` on unsubscribe | Sets of sessions; unknown URIs rejected; dead sessions dropped | Idempotent subscribe/unsubscribe, no crashes |
| Streamable HTTP only | Streamable HTTP (default) or `--stdio` | Shows both transports |
| `ChatOpenAI(model="gpt-4o-mini")` created at import, so the client crashed without `OPENAI_API_KEY` even for demos that need no LLM | LLM created only when needed: Groq (`GROQ_API_KEY`) by default, OpenAI optional; LLM steps skipped when no key is set | Runs offline |
| `uv init` placeholder `main.py` | Removed | Not used |

Pinned: `mcp==1.30.0` (see `pyproject.toml` and `uv.lock`). Python 3.11+.

## Run

```bash
uv sync

# Streamable HTTP: two terminals
uv run server.py          # http://127.0.0.1:8000/mcp/
uv run client.py

# stdio: the client launches the server itself
uv run client.py --stdio

# offline test (starts its own server, no keys)
uv run test_offline.py
```

Optional LLM steps: `export GROQ_API_KEY=...` (or `OPENAI_API_KEY=...`).

## What each step shows

1. **Tools** (`add`, `add_note`, `add_task`): model-controlled actions. With a key, the LLM picks and calls `add`.
2. **Prompts** (`explain_topic`, `quiz_me`): user-controlled templates the client fetches and sends to the model.
3. **Resources and template** (`notes://all`, `tasks://all`, `notes://{index}`): application-controlled read-only context.
4. **Subscriptions**: the client subscribes to `notes://all`; adding a note pushes exactly one `notifications/resources/updated`. Adding a task notifies `tasks://all` subscribers only, and after unsubscribing nothing arrives. A notification carries only the URI, so the client re-reads the resource.

Verified output (HTTP): `notifications received: ['notes://all']`; `test_offline.py`: 18/18 checks passed over HTTP and stdio.
