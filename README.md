# Agentic AI Learning Path

**Beginner-friendly path for LangGraph, agents, Agentic RAG, HITL, and MCP.**

---

## Start Here

**[ROADMAP.md](ROADMAP.md)** — Full Agentic + GenAI roadmap with concepts, must-do projects, interview questions, and links for every phase.

Then:
1. [CONCEPTS.md](CONCEPTS.md) — Core ideas with diagrams
2. [INTERVIEW-QUESTIONS.md](INTERVIEW-QUESTIONS.md) — Practice these out loud
3. [PROJECTS.md](PROJECTS.md) — Must-do projects in order

Work the stages below after reading the roadmap.

---

## Learning Path

```mermaid
graph LR
    A[1 Foundations] --> B[2 LangGraph]
    B --> C[3 ReAct & Tools]
    C --> D[4 Agentic RAG]
    D --> E[5 HITL]
    E --> F[6 Workflows]
    F --> G[7 MCP]
    G --> H[8 Projects]
```

| Stage | Folder | Focus |
|-------|--------|-------|
| 1 | [01-foundations-agents](01-foundations-agents) | Agent vs Agentic AI |
| 2 | [02-langgraph-basics](02-langgraph-basics) | State, nodes, edges, reducers, subgraphs |
| 3 | [03-react-and-tool-calling](03-react-and-tool-calling) | ReAct, tools, streaming, supervisor |
| 4 | [04-agentic-rag](04-agentic-rag) | Grade → rewrite → re-retrieve + production retrieval |
| 5 | [05-human-in-the-loop](05-human-in-the-loop) | Interrupts, parallel interrupts, checkpoints |
| 6 | [06-workflows-and-routing](06-workflows-and-routing) | Routing, subgraphs, map-reduce, multi-agent |
| 7 | [07-mcp-integration](07-mcp-integration) | MCP tools |
| 8 | [08-projects-and-interview](08-projects-and-interview) | Must-do projects + full interview bank |

Each stage folder has a README with concepts, interview questions, and source links.

---

## Setup

```bash
uv sync
cp .env.example .env   # add your API keys
uv run jupyter lab
```

Windows PowerShell:
```powershell
uv sync
copy .env.example .env
uv run jupyter lab
```

Never hardcode API keys. Use `.env`.

---

## Agentic Materials from Nrish_Karik_SataDience

Guides adapted from the agent-related parts of [Nrish_Karik_SataDience](https://github.com/yash9614/Nrish_Karik_SataDience) (`full-stack-ai-with-python`, `generative-ai-mastery/Materials`):

| Guide | Topic |
|-------|-------|
| [03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md](03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md) | CoT tool agent loop, structured steps, tool safety, function calling |
| [02-langgraph-basics/STATE-ROUTING-CHECKPOINTING.md](02-langgraph-basics/STATE-ROUTING-CHECKPOINTING.md) | `add_messages`, conditional routing, MongoDB checkpointing, streaming |
| [04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md](04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md) | Retrieval tools, queued RAG (FastAPI + RQ), multi-source and DataFrame agents |
| [06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md](06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md) | mem0 long-term memory, session isolation, voice agents, local backends |
| [08-projects-and-interview/DEBUGGING-SCENARIOS.md](08-projects-and-interview/DEBUGGING-SCENARIOS.md) | Answered interview questions + Spot-the-Bug agent scenarios |
| [08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md](08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md) | Mermaid diagrams + decision matrices + tool safety checklist |
| [reference/NRISH-AGENTIC-EXTRACT.md](reference/NRISH-AGENTIC-EXTRACT.md) | Source-to-guide mapping |

---

## LangChain & Agentic Materials from the Telusko Course Repo

Guides from [telusko-aliens/agentic-ai-engineering-with-python](https://github.com/telusko-aliens/agentic-ai-engineering-with-python), focused on LangChain and agent engineering:

| Guide | Topic |
|-------|-------|
| [01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md](01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md) | Models, messages, prompts, parsers, LCEL, streaming, Pydantic |
| [03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md](03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md) | Tools, tool loop, `create_agent`, memory, structured output, middleware |
| [06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md](06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md) | CrewAI crews, guardrails, knowledge, flows, full-stack project |
| [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part C](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-c--langchain--agentic-questions-from-the-telusko-course) | Interview questions + Spot-the-Bug scenarios |
| [reference/TELUSKO-AGENTIC-EXTRACT.md](reference/TELUSKO-AGENTIC-EXTRACT.md) | Source-to-guide mapping |

---

## Extra References (optional)

- [reference/BODE-CASICS-AIGEN-EXTRACT.md](reference/BODE-CASICS-AIGEN-EXTRACT.md) — Best materials from bode_casics_aigen (LangGraph crash course, CrewAI, MCP exercise, projects)
- [reference/D-HACKMT-RESOURCES.md](reference/D-HACKMT-RESOURCES.md) — Query transformations, langgraph-life, enterprise agentic RAG
- [reference/ULTIMATE-RAG-BOOTCAMP-DUMP.md](reference/ULTIMATE-RAG-BOOTCAMP-DUMP.md) — Ultimate RAG Bootcamp dump mapping
- [reference/PRODUCTION-RAG-PIPELINE.md](reference/PRODUCTION-RAG-PIPELINE.md) — Step-by-step production RAG
- [reference/RAGAS-METRICS.md](reference/RAGAS-METRICS.md) — Evaluation metrics
- [reference/TELUSKO-SESSION-MAP.md](reference/TELUSKO-SESSION-MAP.md) — Course session mapping
- [reference/5-STAR-MUST-DOS.md](reference/5-STAR-MUST-DOS.md) — Highest-ROI external projects
- [reference/PYTHON-FOR-GENAI-CONCEPTS.md](reference/PYTHON-FOR-GENAI-CONCEPTS.md) — Clean handbook extract
- [reference/NRISH-AGENTIC-EXTRACT.md](reference/NRISH-AGENTIC-EXTRACT.md) — Agentic materials from Nrish_Karik_SataDience
- [reference/TELUSKO-AGENTIC-EXTRACT.md](reference/TELUSKO-AGENTIC-EXTRACT.md) — LangChain, middleware & CrewAI from the Telusko course repo

Related repos: [generative-ai-learning-path](https://github.com/yash9614/generative-ai-learning-path), [genai-learning-lab](https://github.com/yash9614/genai-learning-lab), [Ultimate-RAG-Bootcamp](https://github.com/yash9614/Ultimate-RAG-Bootcamp-LangChain-LangGraph-LangSmith).

---

**Next step:** Open [ROADMAP.md](ROADMAP.md).
