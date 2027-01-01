# Agentic AI Learning Path

**Spine: Telusko Agentic AI course.**  
Target stack: LangGraph + RAG + FastAPI + Docker.

Other sources (Krish Naik bootcamps, Codebasics, Nrish, Sourangshu Pal, d-hackmt) are optional reading in `reference/`.

---

## Start Here

1. [ROADMAP.md](ROADMAP.md) — short sequenced path (Telusko order)
2. [PROJECTS.md](PROJECTS.md) — two priority projects only
3. [reference/9-AGENTIC-AI-CONCEPTS.md](reference/9-AGENTIC-AI-CONCEPTS.md) — mental model (Harness, Memory & State, Skills, RAG, MCP, Evals, Orchestration, Multi-Agent, A2A)
4. [reference/5-LAYERS-AI-ENGINEERING.md](reference/5-LAYERS-AI-ENGINEERING.md) — Prompt → Context → Harness → Loop → Graph progression
5. [reference/23-AI-ENGINEERING-CONCEPTS.md](reference/23-AI-ENGINEERING-CONCEPTS.md) — 23-concept checklist (tokens through LLMOps)
6. Work the stages below in order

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
# add GROQ_API_KEY (open-weight models on Groq; OPENAI_API_KEY only if you use OpenAI)
```

`pyproject.toml` and `.env.example` are in the repo root.  
Never hardcode API keys.

**Runnable LangGraph examples:** [02-langgraph-basics/examples/](02-langgraph-basics/examples/)

---

## Priority Projects (only two)

See [PROJECTS.md](PROJECTS.md) and the specs in `08-projects-and-interview/`.

1. **Support-ticket triage agent** — LangGraph + RAG (pgvector) + FastAPI + Docker + eval script  
2. **HITL approval variant** of the same agent

Run both from [projects/support-triage/](projects/support-triage/README.md).

Everything else is optional.

---

## Resources and Further Reading

See [RESOURCES.md](RESOURCES.md) for optional deep dives, interview practice, industry guides and runnable examples.
