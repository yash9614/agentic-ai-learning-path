# Agentic + GenAI Roadmap

**Single starting point.** Concepts, must-do projects, interview questions, and links in one place.

---

## Phase 0 — Foundations (1–2 weeks)

**Concepts to know**
- What is an LLM, embedding, token, temperature
- Basic RAG pipeline: load → chunk → embed → retrieve → generate
- Agent vs Agentic AI; ReAct loop (think → act → observe)

**Must-do**
- Call an LLM with structured output (Pydantic)
- Build a tiny RAG over your own documents

**Interview questions**
- Difference between Generative AI and Agentic AI?
- Walk through a basic RAG pipeline.
- What is temperature?

**Links**
- [CONCEPTS.md](CONCEPTS.md)
- [genai-learning-lab](https://github.com/yash9614/genai-learning-lab) → 01-foundations, 02-vector-databases
- [generative-ai-learning-path](https://github.com/yash9614/generative-ai-learning-path) → 01-Foundations, 02-LangChain-Basics

---

## Phase 1 — LangGraph Basics (1 week)

**Concepts to know**
- StateGraph, nodes, edges, conditional edges
- Reducers for parallel writes
- Checkpointer (InMemory, SQLite)
- Streaming modes

**Must-do**
1. Simple State Graph with a conditional edge
2. Parallel + Reducer graph

**Interview questions**
- What is a StateGraph?
- How do reducers work?
- Difference between a normal edge and `Command`?

**Links**
- [02-langgraph-basics](02-langgraph-basics)
- [State, Routing & Checkpointing examples](02-langgraph-basics/STATE-ROUTING-CHECKPOINTING.md)
- [d-hackmt/langgraph-life](https://github.com/d-hackmt/langgraph-life) → 01-basics, 02-components
- [sourangshupal/langraph-tutorials](https://github.com/sourangshupal/langraph-tutorials)

---

## Phase 2 — Tools & ReAct Agents (1 week)

**Concepts to know**
- Tool / function calling
- ReAct pattern
- Multi-tool agent that stops correctly

**Must-do**
- ReAct agent with 2+ tools (search + calculator or custom)

**Interview questions**
- How does tool calling work?
- Explain the ReAct pattern.
- How do you prevent infinite loops?

**Links**
- [03-react-and-tool-calling](03-react-and-tool-calling)
- [From-Scratch Tool Agent](03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md)
- Telusko agents project (see [TELUSKO-SESSION-MAP](reference/TELUSKO-SESSION-MAP.md))

---

## Phase 3 — Production RAG + Agentic RAG (2 weeks) — Critical

**Concepts to know**
- Hybrid search (dense + BM25 + Reciprocal Rank Fusion)
- Reranking / MMR
- Query transformations: rewrite, step-back, multi-query, HyDE, decomposition
- Agentic RAG loop: grade → rewrite → re-retrieve
- Corrective RAG (CRAG), Adaptive RAG
- Evaluation split: retrieval (Hit@K, Recall@K) vs generation (Faithfulness, Relevancy)
- RAGAS metrics
- Incremental index updates

**Must-do**
1. Agentic / Corrective RAG loop
2. Upgrade with hybrid search + reranking
3. Measure with Hit@K + Faithfulness (or full RAGAS)

**Interview questions**
- Agentic RAG vs naive RAG?
- Explain Corrective RAG flow.
- Hybrid search + RRF vs pure vector?
- If the answer is wrong, how do you tell retrieval vs generation failure?
- Name three RAGAS metrics.
- What is HyDE / step-back / multi-query?

**Links**
- [04-agentic-rag](04-agentic-rag)
- [reference/PRODUCTION-RAG-PIPELINE.md](reference/PRODUCTION-RAG-PIPELINE.md)
- [reference/RAGAS-METRICS.md](reference/RAGAS-METRICS.md)
- [reference/D-HACKMT-RESOURCES.md](reference/D-HACKMT-RESOURCES.md) (query-transformations + 8hr-MARATHON)
- [reference/ULTIMATE-RAG-BOOTCAMP-DUMP.md](reference/ULTIMATE-RAG-BOOTCAMP-DUMP.md)
- [d-hackmt/query-transformations](https://github.com/d-hackmt/query-transformations)
- [Ultimate-RAG-Bootcamp](https://github.com/yash9614/Ultimate-RAG-Bootcamp-LangChain-LangGraph-LangSmith)

---

## Phase 4 — HITL, Workflows & Multi-Agent (1–2 weeks)

**Concepts to know**
- Human-in-the-loop interrupts (including parallel and tool-level)
- Durable checkpointer (SQLite/Postgres)
- Subgraphs, Send / map-reduce, dynamic nodes
- Supervisor, handoffs, orchestrator-worker patterns
- Short-term (thread_id) vs long-term (user_id / store) memory

**Must-do**
1. HITL approval agent with SqliteSaver
2. Subgraph or multi-agent supervisor (simple)

**Interview questions**
- When and how do you use HITL?
- Supervisor vs handoffs?
- Short-term vs long-term memory isolation?

**Links**
- [05-human-in-the-loop](05-human-in-the-loop)
- [06-workflows-and-routing](06-workflows-and-routing)
- [d-hackmt/langgraph-life](https://github.com/d-hackmt/langgraph-life) → 04-workflows, 05-HITL

---

## Phase 5 — MCP & Production Patterns (1 week)

**Concepts to know**
- Model Context Protocol (MCP) as a tool interface
- Guardrails before retrieval
- Semantic caching, observability, cost/latency control

**Must-do**
- MCP-enabled agent (tools via MCP server)

**Interview questions**
- What is MCP and why use it?
- Why put guardrails before retrieval?
- How do you control cost and latency?

**Links**
- [07-mcp-integration](07-mcp-integration)
- [d-hackmt/8hr-MARATHON](https://github.com/d-hackmt/8hr-MARATHON) (guardrails + FlashRank + RAGAS)
- [MCP_PROJECTS_oo3](https://github.com/yash9614/MCP_PROJECTS_oo3)

---

## Phase 6 — Capstone Projects (ongoing)

**Must-do (priority order)**
1. Telusko Final Project — multi-agent supervisor + RAG (pgvector) + MCP + Postgres memory + FastAPI
2. Full-stack hybrid agent (Project Streak travel agent or similar)
3. End-to-end Streamlit RAG app (see Ultimate RAG Bootcamp `endtoendproject`)

**Links**
- [PROJECTS.md](PROJECTS.md)
- [08-projects-and-interview/MUST-DO-PROJECTS.md](08-projects-and-interview/MUST-DO-PROJECTS.md)
- [reference/5-STAR-MUST-DOS.md](reference/5-STAR-MUST-DOS.md)
- [reference/TELUSKO-SESSION-MAP.md](reference/TELUSKO-SESSION-MAP.md)

---

## Full Interview Bank

Practice from:
- [INTERVIEW-QUESTIONS.md](INTERVIEW-QUESTIONS.md) (top-level)
- [08-projects-and-interview/INTERVIEW-QUESTIONS.md](08-projects-and-interview/INTERVIEW-QUESTIONS.md) (full bank)

---

## How to Use This Roadmap

1. Start at Phase 0.
2. For each phase, read the concepts, do the must-do projects, and answer the interview questions out loud.
3. Use the links to go deeper only when needed.
4. Track progress by checking off projects in [PROJECTS.md](PROJECTS.md).

**Next step:** Open [CONCEPTS.md](CONCEPTS.md) then begin Phase 0.

## Reference-Based Agent Guides

- [Retrieval as a Tool & Queued RAG](04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md)
- [Memory Agents, Voice Agents & Session State](06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md)
- [Answered Questions & Debugging Scenarios](08-projects-and-interview/DEBUGGING-SCENARIOS.md)
- [Diagrams & Decision Matrices](08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md)
- [Source mapping](reference/NRISH-AGENTIC-EXTRACT.md)

## Telusko LangChain & CrewAI Guides

- [LangChain Core Building Blocks](01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md)
- [LangChain Tools, create_agent & Middleware](03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md)
- [CrewAI Crews & Flows](06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md)
- [Source mapping](reference/TELUSKO-AGENTIC-EXTRACT.md)

## Sourangshu Pal LangChain Tutorials

- [LangChain Runnables, Loaders & External Retrievers](01-foundations-agents/LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md)
- [LangChain Agents: ReAct to Deep Agents](03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md)
- [Interview questions Q55–Q76 & scenarios S34–S43](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-e--langchain-questions-from-the-sourangshu-pal-krish-naik-academy-tutorials)
- [Source mapping](reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md)
