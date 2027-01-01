# Roadmap — Telusko Spine

**Only path that matters:** follow the Telusko course session order.  
Everything else is optional reading.

---

## Phase 1 — Foundations (Telusko early sessions)
- Agentic mindset: brain with no hands
- First LLM calls, structured output
- Python gaps: `.env`, async

## Phase 2 — LangGraph Foundations → HITL
**Primary guide:** [LANGGRAPH-FOUNDATIONS-TO-HITL.md](02-langgraph-basics/LANGGRAPH-FOUNDATIONS-TO-HITL.md)

- State, nodes, edges, conditional edges
- Parallel nodes + reducers (including custom)
- Loops with retry counters
- Tools inside a graph
- `interrupt()` + durable checkpointer (SQLite)
- Parallel interrupts, subgraphs
- `Command` and `Send`
- Interview practice: [Codebasics LangGraph interview questions](08-projects-and-interview/CODEBASICS-LANGGRAPH-INTERVIEW.md) — 8 questions with links to answers

## Phase 3 — Tools & ReAct
- Tool calling loop
- `create_agent` + middleware (when you reach those sessions)

## Phase 4 — Agentic RAG
- Grade → rewrite → re-retrieve
- Hybrid search (BM25 + RRF)
- Evaluation metrics

## Phase 5 — HITL & Workflows
- Durable checkpoints that survive restart
- Subgraphs, supervisor patterns
- CrewAI (optional, after LangGraph is solid)

## Phase 6 — MCP
- Tools via MCP server

## Phase 7 — Two Priority Projects
1. Support-ticket triage agent (LangGraph + RAG + FastAPI + Docker + eval)
2. HITL approval variant of the same agent

See [PROJECTS.md](PROJECTS.md) for specs and [projects/support-triage/](projects/support-triage/README.md) for the runnable implementation.

---

## Optional / Archive
All other sources (bootcamp dumps, Nrish, Sourangshu Pal, d-hackmt, Codebasics) are in `reference/`.  
Use them only after the Telusko spine and the two projects are done.

---

## Best External Resources
[reference/BEST-OF-EXTERNAL-REPOS.md](reference/BEST-OF-EXTERNAL-REPOS.md) — curated highest-signal notebooks and diagrams from sourangshupal, d-hackmt, and sunnysavita10.
