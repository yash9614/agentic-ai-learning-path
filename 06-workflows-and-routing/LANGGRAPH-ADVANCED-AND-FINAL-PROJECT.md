# Advanced LangGraph Patterns & Full-Stack Capstone (Meal Planner Kitchen Team)

> Synthesized from Telusko's `Advance LangGraph 14-11-2026`, `Advance LangGraph (part - 2) 15-11-2026`, `Agents in Langgraph 21-11-2026` (21 progressive programs), and `Agentic AI Final Project 22-11-2026`.

---

## 1. Progressive LangGraph Agent Patterns (`Agents in Langgraph 21-11-2026`)

The 21 scripts in Telusko's LangGraph Agents module map directly to real production milestones:

| Pattern | Scripts | When to Use |
|---------|---------|-------------|
| **Graph-as-a-Tool & Recursion Limits** | `4_agent_with_recursion.py`, `5_agent_graph_as_tool.py` | Encapsulate a specialist subgraph behind a clean tool interface; always set `recursion_limit` to prevent infinite tool loops |
| **Streaming Modes** | `7_agent_streaming.py` – `13_stream_tasks.py` | Choose `values` (full state snapshots), `updates` (per-node diffs), `messages` (token streaming to UI), or `custom` (progress events) |
| **Agent by Hand** | `14_agent_by_hand.py` | Explicit `StateGraph` loop (`llm -> should_continue -> tools -> llm`) when you need custom middleware, token budgets, or audit hooks |
| **Human Approval (HITL)** | `15_human_approval.py` | Pause via `interrupt()` before side-effecting tool calls; resume via `Command(resume=...)` using a durable checkpointer |
| **Plan-and-Execute** | `16_plan_and_execute.py` | Separate upfront planning from step-by-step execution + replanning for multi-step analytical tasks |
| **Multi-Agent Supervisor** | `17_multi_agent_supervisor.py`, `18_supervisor_graph.py` | Central supervisor routes tasks to isolated specialist sub-agents wrapped as tools |
| **Agent Handoffs** | `19_agents_handoff.py` | Peer-to-peer transfer using `Command(goto="target_agent", update=...)` when specialists own whole conversation phases |
| **Orchestrator-Workers (Map-Reduce)** | `20_orchestration_workers.py` | Dynamic fan-out with `Send("worker", payload)` for parallel subtasks (e.g., research N sections simultaneously), then synthesize |
| **Deep Agent** | `21_deep_agent.py` | Combines planning todos, filesystem/scratchpad offloading, and sub-agent delegation for long-horizon tasks |

---

## 2. Capstone Architecture: Meal Planner Kitchen Team (`Agentic AI Final Project 22-11-2026`)

This full-stack project unifies **every major pillar** of Agentic AI—Multi-Agent Supervisor, pgvector RAG, MCP tools, Postgres short-term + long-term memory, strict user isolation, and FastAPI + Web UI + CLI:

```mermaid
flowchart TB
    CLI["CLI / Web Frontend<br/>(cli/chat.py, frontend/)"] --> API["FastAPI Backend"]
    API --> SUP["Head Chef Supervisor<br/>(agents/head_chef.py)<br/>Short-Term: AsyncPostgresSaver<br/>+ trim_history (last 10 msgs)"]
    SUP --> MEM["Long-Term Memory<br/>(agents/memory.py)<br/>Namespace: ('users', user_id, ...)"]
    SUP --> REC["Recipe Specialist<br/>(agents/recipe_agent.py)"]
    SUP --> GRO["Grocery / Nutrition Specialist<br/>(agents/grocery_agent.py)"]
    REC --> PGV[("PostgreSQL + pgvector<br/>(recipes/*.md ingested via rag/ingest_recipes.py)")]
    GRO --> MCP["FastMCP Server<br/>(mcp_server/server.py)<br/>Streamable HTTP: get_nutrition, get_price"]
```

### Five Production Design Lessons from the Capstone

1. **Agent Isolation:** Each specialist receives *only* its own tools and *only* the delegated task text—not the full messy parent chat transcript. This cuts token cost and eliminates cross-tool confusion.
2. **Context-Injected `user_id`:** `user_id` is passed via runtime `context=` (config), **never** extracted from LLM tool arguments, preventing one user from reading or overwriting another user's preferences.
3. **Dual Memory Architecture:**
   - **Short-term (conversation state):** `AsyncPostgresSaver` keyed by `thread_id`.
   - **Long-term (cross-session preferences):** Postgres Store namespaced as `("users", user_id, "preferences")`, injected into the system prompt via middleware before each model call.
4. **History Trimming Without Data Loss:** `trim_history` sends only the last 10 messages to the LLM to keep latency and token cost bounded, while the **full conversation history remains persisted in Postgres** for `/history` and auditing.
5. **Open-Weight Swap (Groq + Hugging Face):** Replace `ChatOpenAI` with `ChatGroq(model="llama-3.3-70b-versatile", temperature=0)` for the supervisor/specialists and `OpenAIEmbeddings` with `HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")` in `rag/ingest_recipes.py` so the entire stack runs locally + on Groq's free tier.
