# 9 Agentic AI Concepts You Need to Learn

Concise framework covering the runtime, knowledge, tools, quality, and collaboration layers of production agents.

These map onto the existing learning path. Use this as a mental model and interview checklist.

---

## Foundations

### 1. Harness
**The runtime around the model.**

- **Context**: prompts, skills, memory injected into the LLM call
- **Tools**: bash, search, files, APIs the agent can call
- **Control loop**: plan → act → observe → check (ReAct / agent loop)
- **Persist**: files, git, progress, checkpoints so work survives restarts

Without a solid harness, the model has no hands and no memory of what it did.

**In this path**: LangGraph control loop + tools + checkpointer (stages 2–3).

### 2. Memory & State
**What the agent knows, and where it is.**

| | Memory | State |
|---|--------|-------|
| **Scope** | Long-term, survives across sessions | This task only |
| **Examples** | User preferences, past decisions, knowledge | Current step, tool results, messages |
| **Persistence** | Persists | Resets |

**In this path**: Checkpointer (short-term) + Store / external DB (long-term). See CONCEPTS.md Memory section.

### 3. Skills
**Instructions loaded only when needed.**

- Modular `SKILL.md` files (name + description + full instructions)
- Agent sees the description always; loads full instructions only if relevant
- Keeps the context window clean instead of dumping every procedure into every prompt

**In this path**: Pattern for organizing tool descriptions, system prompts, or dynamic context injection. Complements MCP tools and LangGraph nodes.

---

## Context, Tools & Quality

### 4. RAG
**Look it up before answering.**

Question → Retrieve → Add to context → LLM → Grounded answer.

**Agentic RAG**: the agent decides *when* and *what* to retrieve (grade → rewrite → re-retrieve).

**In this path**: Stage 4 + [reference/PRODUCTION-RAG-PIPELINE.md](PRODUCTION-RAG-PIPELINE.md).

### 5. MCP (Model Context Protocol)
**One standard way to connect tools and data.**

Host app (Agent + MCP client) ↔ MCP server (Tools, Data, Prompts).

- Write tools once, expose to any agent
- Separation of concerns: agent logic vs tool implementation
- Test tools independently before the agent touches them

**In this path**: Stage 7 + extensive guides in `07-mcp-integration/`.

### 6. Evals
**Measure whether the agent actually works.**

Test cases → Agent runs → Output → Score vs expected → Report.

> If you can’t measure it, you can’t ship it.

**In this path**: RAGAS metrics, LangSmith tracing, pass-rate tests. See CONCEPTS.md Evaluation section and `reference/RAGAS-METRICS.md`.

---

## Working Together

### 7. Orchestration
**The logic for who does what, and when.**

Planner / Router → Workers → Results.

Patterns: Route • Sequence • Parallel • Hand off.

**In this path**: Stage 6 (workflows, routing, supervisor).

### 8. Multi-Agent Systems
**Specialists, each with its own role and context.**

Example: Researcher + Writer + Reviewer coordinated around a Goal.

Each specialist has a narrow prompt, tools, and context. A supervisor or shared goal routes work.

**In this path**: Stage 6 multi-agent patterns + Telusko Meal Planner final project.

### 9. A2A (Agent-to-Agent)
**A shared protocol so agents from different systems can talk.**

- Agent card (skills, endpoint)
- Tasks, messages, artifacts exchanged between Agent A and Agent B
- Enables cross-framework or cross-organization agent collaboration

**In this path**: Covered in `07-mcp-integration/` (A2A guides and examples).

---

## How They Fit Together

```mermaid
graph TD
    H[1. Harness<br/>runtime + tools + loop] --> M[2. Memory & State]
    H --> S[3. Skills]
    H --> R[4. RAG]
    H --> MCP[5. MCP]
    R --> E[6. Evals]
    MCP --> E
    E --> O[7. Orchestration]
    O --> MA[8. Multi-Agent]
    MA --> A2A[9. A2A]
```

**Interview tip**: When asked “how do you build a reliable agent?”, walk through the harness → memory/state → tools (MCP or skills) → RAG when needed → evals → orchestration/multi-agent if required.

---

*Added from visual “9 Agentic AI Concepts” framework. Cross-links to CONCEPTS.md, stage folders, and existing MCP/A2A/RAG guides.*
