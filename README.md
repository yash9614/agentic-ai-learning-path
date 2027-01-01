# Agentic AI Learning Path

**Spine: Telusko Agentic AI course.**  
Target stack: LangGraph + RAG + FastAPI + Docker.

Other sources (Krish Naik bootcamps, Codebasics, Nrish, Sourangshu Pal, d-hackmt) are optional reading in `reference/`.

---

## Start Here

1. Complete the [setup](#setup) below.
2. Work through the eight numbered stages in order, starting with [01 — Foundations](01-foundations-agents/README.md). The [roadmap](ROADMAP.md) maps each stage to the Telusko course phases.
3. After each stage, check its [Done when checklist](#done-when) and answer the reflection questions before moving on.

## Learning Path

About **60 hours** of focused study: 6 weeks at 10 hours a week, or 10 weeks at 6 hours a week. This covers the core guides, hands-on exercises and both projects. Optional deep dives, CrewAI and `reference/` take additional time.

| Order | Stage | Focus | Hours | [ROADMAP](ROADMAP.md) |
|---|---|---|---:|---|
| 1 | [01 — Foundations](01-foundations-agents/README.md) | Agentic mindset, first LLM calls, structured output | 4 | Phase 1 |
| 2 | [02 — LangGraph basics](02-langgraph-basics/README.md) | State, nodes, edges, reducers, [conversation memory](02-langgraph-basics/CONVERSATION-MEMORY-AND-STATE-SCHEMAS.md) | 8 | Phase 2 |
| 3 | [03 — ReAct and tool calling](03-react-and-tool-calling/README.md) | Tools, ReAct, `create_agent`, middleware | 6 | Phase 3 |
| 4 | [04 — Agentic RAG](04-agentic-rag/README.md) | Corrective / adaptive RAG, hybrid search, evaluation | 8 | Phase 4 |
| 5 | [05 — Human-in-the-loop](05-human-in-the-loop/README.md) | Interrupts, durable checkpoints | 4 | Phase 5 |
| 6 | [06 — Workflows and routing](06-workflows-and-routing/README.md) | Routing, subgraphs, multi-agent systems, [long-term memory](06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md); CrewAI optional | 6 | Phase 5 |
| 7 | [07 — MCP integration](07-mcp-integration/README.md) | MCP tools, servers and clients; A2A overview | 4 | Phase 6 |
| 8 | [08 — Projects and interview](08-projects-and-interview/README.md) | Project 1 (10 h), Project 2 (4 h), [interview practice](08-projects-and-interview/INTERVIEW-QUESTIONS.md) (6 h) | 20 | Phase 7 |
| | **Total** | **40 h for stages 01–07 + 20 h for stage 08** | **60** | |

You can start Project 1 after stage 04 and add Project 2 after stage 05, then continue with stages 06 and 07. The broader [unified learning map](reference/UNIFIED-LEARNING-MAP.md#-recommended-unified-path-aligned-to-this-repos-stages) gives a longer, week-based plan that includes external courses.

## Priority Projects (only two)

These are the **main practical outcomes** of this path. Both run from one implementation: [projects/support-triage/](projects/support-triage/README.md), offline without an API key or with open-weight models on Groq.

| Project | What you build | Read and run |
|---|---|---|
| **1. Support-ticket triage agent** | LangGraph + RAG (pgvector) + FastAPI + Docker + eval script | [Full spec](08-projects-and-interview/PROJECT-1-SUPPORT-TRIAGE-SPEC.md) · [Definition of Done](PROJECTS.md#project-1--definition-of-done) |
| **2. HITL approval variant** of the same agent | Human approval through interrupts, durable checkpoints, resume after a restart | [Requirements and Definition of Done](PROJECTS.md#project-2--definition-of-done) · [Demo](projects/support-triage/README.md#try-it) |

To learn by building, follow [Build it yourself](projects/support-triage/README.md#build-it-yourself). See [PROJECTS.md](PROJECTS.md) and the specs in `08-projects-and-interview/`. Everything else is optional.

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

## Done When

**01 — Foundations.** You are done when:

- [ ] You can explain when a fixed chain is enough and when a task needs an agent loop with a stop condition.
- [ ] You have run the [LCEL and structured-output example](01-foundations-agents/examples/01_lcel_and_structured.py) and validated a model response with Pydantic.

**02 — LangGraph basics.** You are done when:

- [ ] You have built a graph with conditional routing, a loop with a retry limit, and parallel nodes combined by a reducer.
- [ ] You have kept two conversations separate with a checkpointer and different `thread_id` values.

**03 — ReAct and tool calling.** You are done when:

- [ ] You have built an agent with at least two tools that stops when the task is done or a step limit is reached.
- [ ] You can trace a tool call from the model's request to the tool result, and handle an unknown tool or a tool error.

**04 — Agentic RAG.** You are done when:

- [ ] You have built a grade → rewrite → retrieve loop and compared it with one-shot RAG.
- [ ] You have measured retrieval (Hit@K) separately from answer quality (faithfulness).

**05 — Human-in-the-loop.** You are done when:

- [ ] A sensitive action pauses with `interrupt()` and continues with `Command(resume=...)`.
- [ ] The paused run survives a process restart using `SqliteSaver` and the same `thread_id`.

**06 — Workflows and routing.** You are done when:

- [ ] You have built a parent graph with a subgraph and implemented orchestrator-worker or evaluator-optimizer.
- [ ] You can justify using a fixed workflow, a single agent, or several agents for the same task.

**07 — MCP integration.** You are done when:

- [ ] A LangGraph agent discovers and calls tools from at least one MCP server.
- [ ] You can distinguish tools, resources and prompts, and explain which checks must run on the server.

**08 — Projects and interview.** You are done when:

- [ ] You have worked through the [Definition of Done for both projects](PROJECTS.md), recorded your own evaluation numbers, and noted anything still unverified.
- [ ] You can draw the architecture and explain your main design choices and failure cases out loud.

---

## Examples, Projects and Resources

- [examples/](examples/) — standalone runnable demos, including [CrewAI](examples/crewai-support-triage/README.md), [MCP](examples/course-mcp-project/README.md), [A2A](examples/course-a2a-project/README.md) and [production patterns](examples/production-patterns/README.md).
- [projects/](projects/) — the two priority projects in [support-triage](projects/support-triage/README.md).
- [scripts/](scripts/README.md) — offline verification scripts that need no API keys.
- [INTERVIEW-QUESTIONS.md](INTERVIEW-QUESTIONS.md) and the [interview question bank](08-projects-and-interview/INTERVIEW-QUESTIONS.md) — interview practice.
- [RESOURCES.md](RESOURCES.md) — the original [course-order overview](RESOURCES.md#core-path-telusko-session-order), [background reading](RESOURCES.md#start-here), optional deep dives, industry guides and further interview material.

Structure inspired by [harsh-aranga/ai-engineering-bootcamp](https://github.com/harsh-aranga/ai-engineering-bootcamp) (ordered stages with time estimates, completion checklists and reflection questions).
