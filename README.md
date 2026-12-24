# Agentic AI Learning Path

**Spine: Telusko Agentic AI course.**  
Target stack: LangGraph + RAG + FastAPI + Docker.

Other sources (Krish Naik bootcamps, Codebasics, Nrish, Sourangshu Pal, d-hackmt) are optional reading in `reference/`.

---

## Start Here

1. [ROADMAP.md](ROADMAP.md) — short sequenced path (Telusko order)
2. [PROJECTS.md](PROJECTS.md) — two priority projects only
3. Work the stages below in order

---

## Core Path (Telusko session order)

```mermaid
graph LR
    A[Foundations] --> B[LangGraph Basics → HITL]
    B --> C[Tools & ReAct]
    C --> D[Agentic RAG]
    D --> E[HITL + Durable Checkpoints]
    E --> F[Workflows & Multi-Agent]
    F --> G[MCP]
    G --> H[Two Priority Projects]
```

| Stage | Folder | Focus |
|-------|--------|-------|
| 1 | [01-foundations-agents](01-foundations-agents) | Agentic mindset, first LLM calls |
| 2 | [02-langgraph-basics](02-langgraph-basics) | State, nodes, edges, reducers, foundations → HITL |
| 3 | [03-react-and-tool-calling](03-react-and-tool-calling) | Tools, ReAct, create_agent |
| 4 | [04-agentic-rag](04-agentic-rag) | Corrective / adaptive RAG, hybrid search |
| 5 | [05-human-in-the-loop](05-human-in-the-loop) | Interrupts, checkpoints |
| 6 | [06-workflows-and-routing](06-workflows-and-routing) | Routing, subgraphs, CrewAI (optional) |
| 7 | [07-mcp-integration](07-mcp-integration) | MCP tools |
| 8 | [08-projects-and-interview](08-projects-and-interview) | Interview practice + project specs |

**Key guide:** [02-langgraph-basics/LANGGRAPH-FOUNDATIONS-TO-HITL.md](02-langgraph-basics/LANGGRAPH-FOUNDATIONS-TO-HITL.md)

---

## Setup

```bash
git clone https://github.com/yash9614/agentic-ai-learning-path.git
cd agentic-ai-learning-path
uv sync
cp .env.example .env
# add OPENAI_API_KEY
```

`pyproject.toml` and `.env.example` are in the repo root.  
Never hardcode API keys.

**Runnable LangGraph examples:** [02-langgraph-basics/examples/](02-langgraph-basics/examples/)

---

## Priority Projects (only two)

See [PROJECTS.md](PROJECTS.md) and the specs in `08-projects-and-interview/`.

1. **Support-ticket triage agent** — LangGraph + RAG (pgvector) + FastAPI + Docker + eval script  
2. **HITL approval variant** of the same agent

Everything else is optional.

---

## Provisional / Optional

- A2A and Agent Security guides are provisional (curriculum outline only until sessions land).
- CrewAI, GraphRAG, voice, and other bootcamp materials live in `reference/` as optional reading.

---

## Interview Practice

- **[reference/TELUSKO-MUST-KNOW-EXAMPLES.md](reference/TELUSKO-MUST-KNOW-EXAMPLES.md)** — Must-know code patterns from Telusko (MCP server, interrupt/HITL, reducers, Send, tool calling)
- **[reference/INDUSTRY-AGENTIC-PRACTICES.md](reference/INDUSTRY-AGENTIC-PRACTICES.md)** — Industry-focused practices and strong interview answers
- [INTERVIEW-QUESTIONS.md](INTERVIEW-QUESTIONS.md) — core question list
- [08-projects-and-interview/DEBUGGING-SCENARIOS.md](08-projects-and-interview/DEBUGGING-SCENARIOS.md) — answered questions and spot-the-bug scenarios

Being able to explain *your* design matters more than reciting pre-written answers.

## Industry Guides: MCP Resources & Subscriptions, A2A Security, Production Approvals

- [07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md](07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md) — MCP prompts, resources and subscriptions; A2A agents across frameworks; A2A API-key authentication and per-skill scopes.
- [06-workflows-and-routing/PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md](06-workflows-and-routing/PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md) — LLM recommends, deterministic rules decide, humans approve: production approval design for agent actions with side effects.
- Interview prep: answered questions Q163–Q192 and Spot-the-Bug scenarios S98–S109 in [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part I](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-i--mcp-prompts-resources--subscriptions-a2a-agents-a2a-authentication--production-approvals).

## Industry Guides: LLM Observability & MCP/A2A Integration Debugging (Telusko Parts 33 & 34)

- [06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md](06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md) — why LLM apps need tracing, project/trace/run, enabling LangSmith with Groq / Hugging Face models, monitoring dashboards, P50 vs P99, alerts, playground and model migration, trace privacy, and open-source backends.
- [07-mcp-integration/MCP-A2A-INTEGRATION-DEBUGGING-AND-CLIENT-PITFALLS.md](07-mcp-integration/MCP-A2A-INTEGRATION-DEBUGGING-AND-CLIENT-PITFALLS.md) — project naming trap, MCP client discovery asymmetries, subscription debugging, A2A capabilities vs skills, executor contract, event stream handling, orchestrator grounding, auth edge cases, and reviewer-model choice.
- Interview prep: answered questions Q193–Q222 and Spot-the-Bug scenarios S110–S119 in [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part J](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-j--llm-observability-tracing--monitoring-and-mcp--a2a-integration-debugging).

## Runnable Production Examples

- [examples/production-patterns/](examples/production-patterns/README.md) — MCP notes server and client with subscriptions, A2A hotel agent with API-key auth and per-skill scopes plus client, deterministic refund rules with locked idempotent approvals, LangGraph `interrupt()` approval, LangSmith-traced RAG with custom evaluators, and a LiteLLM fallback chain. Code labs are linked from the MCP/A2A, approvals and observability guides; interview prep: [Part K](08-projects-and-interview/DEBUGGING-SCENARIOS.md).
