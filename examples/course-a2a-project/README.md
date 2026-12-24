# Course A2A Project (trimmed, runnable)

A cleaned-up version of the course `A2A_Project` (Telusko session *MCP & A2A*, 19 Dec 2026): three agents over the **A2A** protocol. The Weather Agent (LangGraph) and the Hotel Agent (CrewAI) each publish an agent card and accept JSON-RPC messages; the Travel Agent (LangGraph) discovers their cards and calls them as tools.

## What changed from the course code

| Course version | This version | Why |
|---|---|---|
| OpenAI `gpt-4o-mini` only; all three scripts crashed at import without `OPENAI_API_KEY` | Groq open-weight model by default (`GROQ_API_KEY`), OpenAI optional, and an **offline mode** with no key: each server calls its own tool directly and the Travel Agent routes by keywords | Runs and can be tested without keys |
| Answers read only from `artifact_update` events | Also reads artifacts from the final `task` event and reports the final task state | Works whichever event shape the server sends |
| Exceptions inside an executor left the task unfinished | Failures end the task in `FAILED` | Clients see a terminal state |
| `uv init` placeholder `main.py` | Removed | Not used |

Pinned: `a2a-sdk[http-server]==1.4.1`, `crewai==1.15.54`, `langgraph==1.3.6` (see `uv.lock`). The A2A SDK 1.x API (`a2a.server.routes`, `create_client`, protobuf task states such as `TASK_STATE_COMPLETED`) differs from older 0.x tutorials, so keep the pin.

## Run

```bash
uv sync
# optional: export GROQ_API_KEY=...

uv run weather_agent.py    # terminal 1: http://127.0.0.1:9001
uv run hotel_agent.py      # terminal 2: http://127.0.0.1:9002
uv run travel_agent.py     # terminal 3

uv run test_offline.py     # offline test, starts its own servers
```

Agent cards: `http://127.0.0.1:9001/.well-known/agent-card.json` and `http://127.0.0.1:9002/.well-known/agent-card.json`.

## What each step shows

1. **Discovery**: the Travel Agent reads each public card to learn the agent's name, URL and skills.
2. **Delegation**: each remote agent runs its own model and tools; the caller only sees the task and its artifacts. That extra model hop is the A2A trade-off: more cost and harder debugging than calling a tool.
3. **Task lifecycle**: `SUBMITTED` -> `WORKING` -> `COMPLETED` (or `FAILED`).
4. **Framework independence**: a LangGraph agent and a CrewAI agent look the same over A2A.

Verified offline: `test_offline.py` 5/5 checks passed.
