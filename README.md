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
uv sync          # requires pyproject.toml (see below)
cp .env.example .env
# add OPENAI_API_KEY and any other keys
```

Minimal `pyproject.toml` and `.env.example` are in the repo root.  
If you prefer pip:

```bash
pip install -r requirements.txt   # if present
```

Never hardcode API keys.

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

[INTERVIEW-QUESTIONS.md](INTERVIEW-QUESTIONS.md) and [08-projects-and-interview/DEBUGGING-SCENARIOS.md](08-projects-and-interview/DEBUGGING-SCENARIOS.md) are for review after you have built the projects.  
Being able to explain *your* design matters more than reciting pre-written answers.
