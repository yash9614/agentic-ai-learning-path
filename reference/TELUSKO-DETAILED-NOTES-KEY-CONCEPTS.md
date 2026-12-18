# Key Concepts from Detailed Telusko Session Notes

> Extracted from the 32+ detailed session notes.  
> Highest-value concepts for LangGraph, CrewAI, RAG, MCP, and production.

---

## Foundations & Agentic Mindset (Parts 1–4)

- LLM = brain with no hands. Tools, RAG, and MCP give it hands.
- Knowledge cutoff and hallucination are why retrieval and tools exist.
- Tokens are the bill.
- Python gaps that matter: JSON, venv, `.env`, `async`/`await`.

## MCP (Parts 8–10)

- Tool-to-tool composition.
- `ToolError` (controlled message) vs unexpected exceptions (masked when `mask_error_details=True`).
- JWT authentication with scopes.
- Progress reporting (`ctx.report_progress`) and notifications.
- GitHub MCP server example.

## RAG Pipeline (Parts 11–16)

- Chunking strategies, overlap, and separators.
- Metadata filtering / self-querying with structured search plans.
- Evaluation: relevance, groundedness, citation accuracy.
- Hybrid search: BM25 + dense vectors + Reciprocal Rank Fusion (RRF).
- Enterprise RAG on Postgres + pgvector with **pre-retrieval RBAC**.
- Secure assistant: auth, audit, least-privilege.

## LangGraph (Parts 21–28)

- State, nodes, edges, conditional routing.
- Parallel nodes and **custom reducers** (keep highest marks, cheapest flight).
- Loops with retry counters.
- HITL: single interrupt, parallel interrupts (resume by id), interrupt inside tools.
- Durable SQLite checkpoints that survive process restart (`SqliteSaver` + same `thread_id`).
- Subgraphs: `.invoke()` (strong isolation) vs attach as node.
- `Command(update=..., goto=...)` and `Command(graph=Command.PARENT, ...)`.
- `Send` for dynamic map-reduce.
- Dynamic nodes and dynamic conditional edges (`path_map`).
- Recursion limits (`GraphRecursionError`) and streaming modes.
- Graph-as-tool pattern.

## CrewAI (Parts 29–32)

- Agents, Tasks, Crews (sequential vs hierarchical).
- Custom tools, knowledge sources, PDFSearchTool / RAG.
- Guardrails and structured Pydantic outputs.
- Flows: `@start`, `@listen`, `@router`, `@persist`.
- Education advisor and support-style routing projects.
- Memory in CrewAI.

## Spec-Driven Development (Part 20 + ssd notes)

- Vibe coding vs Spec-Driven Development (SDD).
- Write the specification **before** the AI writes the code.
- Stages: understand → specify → plan → implement → verify.
- Reduces hallucinated architecture.

## Production Themes

- Isolation (per-user stores, least-privilege tools).
- Durable persistence (SQLite / Postgres checkpointers).
- Evaluation before production.
- Security: RBAC before retrieval, masked errors, no secrets in prompts.
- Async for FastAPI, MCP clients, and async checkpointers.

---

## Related Local Guides

- [LANGGRAPH-FOUNDATIONS-TO-HITL.md](../02-langgraph-basics/LANGGRAPH-FOUNDATIONS-TO-HITL.md)
- [LANGGRAPH-PROGRESSIVE-STUDY-PLAN.md](LANGGRAPH-PROGRESSIVE-STUDY-PLAN.md)
- [CREWAI-CREWS-AND-FLOWS.md](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md)
- [IMPORTANT-CONCEPTS-CHECKLIST-FROM-EXTERNALS.md](IMPORTANT-CONCEPTS-CHECKLIST-FROM-EXTERNALS.md)

**Source:** Detailed Telusko session notes (Parts 1–32 + Spec-Driven Development).
