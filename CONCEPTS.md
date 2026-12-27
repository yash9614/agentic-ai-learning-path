# Core Concepts — Agentic AI

Start here. These are the ideas you must understand before diving into code.

**Mental models:**
- [reference/9-AGENTIC-AI-CONCEPTS.md](reference/9-AGENTIC-AI-CONCEPTS.md) — Harness, Memory & State, Skills, RAG, MCP, Evals, Orchestration, Multi-Agent, A2A
- [reference/5-LAYERS-AI-ENGINEERING.md](reference/5-LAYERS-AI-ENGINEERING.md) — Prompt → Context → Harness → Loop → Graph (for data scientists moving to AI engineering)
- [reference/23-AI-ENGINEERING-CONCEPTS.md](reference/23-AI-ENGINEERING-CONCEPTS.md) — 23-concept checklist (tokens → LLMOps)

## Agent vs Agentic AI

| Term | Meaning |
|------|---------|
| **AI Agent** | A system that perceives, reasons, and takes actions (often using tools) toward a goal. |
| **Agentic AI** | Systems that plan, use tools, self-correct, remember, and collaborate across multiple steps. |

**Agent loop:** think → act (tool or subgraph) → observe → think again (until stop, limit, or human interrupt).

## LangGraph Basics

```mermaid
graph TD
    A[User Input] --> B[State]
    B --> C{Conditional Edge}
    C -->|Tool needed| D[Tool Node]
    D --> B
    C -->|Done| E[Response]
```

- **StateGraph**: Holds shared state between nodes.
- **Nodes**: Functions that read/update state.
- **Edges**: Connect nodes (fixed or conditional).
- **Reducers**: Merge parallel writes to the same field.
- **Checkpointer**: Saves state so you can resume (InMemory, SQLite, Postgres).
- **Subgraph**: One graph used inside another.
- **Command**: Explicit control (`goto`, `update`, `resume`).
- **Send**: Dynamic fan-out (map-reduce).

## ReAct & Tool Calling

Reason → Act (call tool) → Observe → Reason again.

```mermaid
graph LR
    A[Question] --> B[Model + Tools]
    B -->|tool call| C[ToolNode]
    C --> B
    B -->|final| D[Answer]
```

## Agentic RAG

Naive RAG: retrieve once → generate.

Agentic RAG: grade → rewrite query → re-retrieve → (optional web fallback) → generate.

### Production RAG Pipeline

```mermaid
graph TD
    A[Query] --> B[Query Transform]
    B --> C[Hybrid Search<br/>Dense + BM25 + RRF]
    C --> D[Rerank]
    D --> E[Metadata Filter]
    E --> F[LLM + Citations]
    F --> G[Evaluate<br/>Retrieval vs Generation]
```

Production additions:
- Hybrid search (dense + BM25 + Reciprocal Rank Fusion)
- Reranking, metadata filters, query transformation
- Parent-child / contextual chunking
- Citations + source attribution
- Incremental index updates (detect change → index new → delete old)
- Evaluation split: retrieval (Hit@K, Recall@K, MRR) vs generation (Faithfulness, Relevancy)

Full stage list: [reference/PRODUCTION-RAG-PIPELINE.md](reference/PRODUCTION-RAG-PIPELINE.md)

## Human-in-the-Loop (HITL)

Pause the graph for human approval (or parallel interrupts). Resume with `Command(resume=...)`. Use a durable checkpointer (SQLite/Postgres) so it survives restarts.

## Multi-Agent Patterns

- **Supervisor**: One agent routes to specialists.
- **Handoffs**: Agents pass control to each other.
- **Orchestrator-worker**: Central planner + workers.
- **Map-reduce**: Fan-out with `Send`, then reduce.

## MCP (Model Context Protocol)

Standard way to expose tools to agents. Agent calls tools via an MCP client instead of hard-coded functions.

## Memory

| Type | Mechanism | Scope |
|------|-----------|-------|
| Short-term | Checkpointer + `thread_id` | One conversation |
| Long-term | Store + `user_id` | Across conversations |

## Evaluation (RAGAS)

| Metric | Measures | Needs reference? |
|--------|----------|------------------|
| Faithfulness | Claims supported by context | No |
| Response Relevancy | Answers the question | No |
| Context Precision | Relevant chunks ranked high | Optional |
| Context Recall | Reference claims found | Yes |
| Answer Correctness | Factual + semantic match | Yes |

See [reference/RAGAS-METRICS.md](reference/RAGAS-METRICS.md) for details.

---

**Next:** Read [INTERVIEW-QUESTIONS.md](INTERVIEW-QUESTIONS.md) then follow the stages in the main README.

## Reference-Based Deep Dives

- [From-Scratch Tool Agent](03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md)
- [LangGraph State, Routing & Checkpointing](02-langgraph-basics/STATE-ROUTING-CHECKPOINTING.md)
- [Retrieval as a Tool & Queued RAG](04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md)
- [Memory Agents, Voice Agents & Session State](06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md)
- [Diagrams & Decision Matrices](08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md)

- [LangChain Core Building Blocks](01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md)
- [LangChain Tools, create_agent & Middleware](03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md)
- [CrewAI Crews & Flows](06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md)

- [LangChain Runnables, Loaders & External Retrievers](01-foundations-agents/LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md)
- [LangChain Agents: ReAct to Deep Agents](03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md)
