> **RETIRED.** Only two priority projects remain. See [PROJECTS.md](../PROJECTS.md) and the runnable [support-triage implementation](../projects/support-triage/README.md).

# Must-Do Projects

Complete these in order. They map to interview expectations, Telusko course progression, and production patterns from the handbook extract.

## 1. Simple State Graph
**Goal:** Master LangGraph fundamentals.  
**Source:** Telusko programs 1–6 or `1-simplegraph.ipynb`  
**Deliverable:** A working graph with at least one conditional edge.

## 2. Parallel + Reducer Graph
**Goal:** Understand parallel nodes and merging.  
**Source:** Telusko programs 7, 11–15  
**Deliverable:** Fan-out to 2–3 nodes that write the same field via a reducer.

## 3. ReAct Tool-Calling Agent
**Goal:** Production-style agent with tools.  
**Source:** Telusko agents project (`2_agents_with_tools.py`, `3_agent_with_multiple_tools.py`) or original ReAct notebooks  
**Deliverable:** Agent that uses 2+ tools and stops correctly. Add streaming if time allows.

## 4. Agentic / Corrective RAG (with Production Retrieval)
**Goal:** Retrieval that can self-correct.  
**Source:** Original agentic/corrective RAG notebooks + production RAG guide + [PYTHON-FOR-GENAI-CONCEPTS.md](../reference/PYTHON-FOR-GENAI-CONCEPTS.md)  
**Deliverable:** Grade → rewrite → re-retrieve loop.  
**Stronger version:** Use hybrid search (dense + BM25 + RRF), cross-encoder reranking, and parent-child chunking. Measure with Hit@K + RAGAS.

See [PRODUCTION-RAG-GUIDE.md](https://github.com/yash9614/generative-ai-learning-path/blob/main/03-RAG-Systems/PRODUCTION-RAG-GUIDE.md).

## 5. Human-in-the-Loop Agent
**Goal:** Safe agents.  
**Source:** Telusko programs 16–23 (including parallel interrupts and tool interrupts)  
**Deliverable:** Approval gate on a sensitive action, preferably with SqliteSaver so it survives restart.

## 6. Subgraph Workflow
**Goal:** Composition.  
**Source:** Telusko programs 24–30  
**Deliverable:** Parent graph that embeds or invokes a subgraph (optionally with HITL inside the subgraph).

## 7. Routing Agent / Multi-Source
**Goal:** Intelligent tool/source selection.  
**Deliverable:** Router between vector DB and web search.

## 8. MCP-Powered Agent
**Goal:** Modern tool architecture.  
**Sources:** MCP session folders + [MCP_PROJECTS_oo3](https://github.com/yash9614/MCP_PROJECTS_oo3)  
**Deliverable:** LangGraph agent calling tools via MCP.

## 9. Agents with Memory & Streaming
**Goal:** Production feel.  
**Source:** Telusko `agents` project (programs 6–9) + memory programs 31–34  
**Deliverable:** Agent with checkpointer memory and streaming output. Understand short-term (thread_id) vs long-term (user_id / store).

## 10. Full-Stack Hybrid Agent (Project Streak)
**Goal:** End-to-end practical application with dual paths.  
**Source:** [yash9614/project_streak_](https://github.com/yash9614/project_streak_) — especially `projects/00-travel-planning-agent`  
**Deliverable:** Run the Travel Planning Agent (Streamlit direct + FastAPI + MCP). Add one new tool or knowledge document. Understand the dual-path design.

## 11. Telusko Final Project — Meal Planner (High priority)
**Goal:** Multi-agent supervisor + RAG + MCP + short/long-term memory in one system.  
**Source:** `Agentic AI Final Project 22-11-2026/Project`  
**Deliverable:** Run the full stack (Docker Postgres + pgvector, MCP server, CLI or FastAPI frontend). Understand how the supervisor routes to specialists and how memory is isolated by user.  
**Key skills:** Multi-agent supervisor, RAG with pgvector, MCP tools, Postgres-backed memory, FastAPI + frontend, message trimming.

## Optional Advanced

- GraphRAG multi-hop over a small knowledge graph (see handbook extract).
- Semantic caching in front of a FastAPI + SSE agent endpoint.
- Evaluate one of the above with RAGAS (Faithfulness, Answer Relevancy, Context Precision/Recall).

---

**Interview tip:** Be ready to explain design decisions, failure modes, and how you would productionize each project (observability, evaluation, cost control, guardrails, durable checkpoints, hybrid retrieval, reranking).

## From Nrish_Karik_SataDience (Practical Agent Builds)

### 12. CoT Tool-Calling Agent from Scratch
**Guide:** [FROM-SCRATCH-TOOL-AGENT.md](../03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md)  
**Deliverable:** START → PLAN → TOOL → OBSERVE → OUTPUT loop with structured steps, a step limit, safe tool lookup, and no arbitrary shell tool. Re-implement with native tool calling and compare.

### 13. LangGraph Chatbot with MongoDB Checkpointing
**Guide:** [STATE-ROUTING-CHECKPOINTING.md](../02-langgraph-basics/STATE-ROUTING-CHECKPOINTING.md)  
**Deliverable:** Chatbot that remembers per `thread_id` across restarts; add an evaluator/fallback route that actually checks answer quality.

### 14. Queued RAG / Agent API
**Guide:** [RETRIEVAL-TOOLS-AND-QUEUED-RAG.md](../04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md)  
**Deliverable:** FastAPI + RQ service where retrieval is a tool; fix the async worker and job-status bugs; return status and 404 for unknown jobs.

### 15. Long-Term Memory Agent (mem0)
**Guide:** [MEMORY-VOICE-DATA-AGENTS.md](../06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md)  
**Deliverable:** Search → inject → answer → save loop with per-user ids; verify two users stay isolated.

### 16. Voice Agent with Tools
**Guide:** [MEMORY-VOICE-DATA-AGENTS.md](../06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md#4-voice-agents-voice_agent)  
**Deliverable:** STT → tool agent → TTS, with handling for unrecognised speech and short spoken answers.

### 17. Agent Debugging Drill
**Guide:** [DEBUGGING-SCENARIOS.md](DEBUGGING-SCENARIOS.md#part-b--spot-the-bug-agent-debugging-scenarios)  
**Deliverable:** Reproduce three Spot-the-Bug scenarios and document root cause → fix.

## From the Telusko LangChain & CrewAI Sessions

### 18. LangChain Chain Basics
**Guide:** [LANGCHAIN-CORE-BUILDING-BLOCKS.md](../01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md)  
**Deliverable:** Build `prompt | model | parser`, chain a translation step, stream output, and print token usage.

### 19. Support Agent with `create_agent`
**Guide:** [LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md)  
**Deliverable:** Multi-tool support agent with validated tool inputs, memory per `thread_id`, streamed steps, and structured output including `needs_human`.

### 20. Middleware Hardening
**Guide:** [LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md §9](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md#9-agent-middleware)  
**Deliverable:** Add PII redaction, tool retries, summarisation, and dynamic tool selection; test each with edge cases.

### 21. CrewAI Flow with Routing and Persistence
**Guide:** [CREWAI-CREWS-AND-FLOWS.md](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md)  
**Deliverable:** A flow that classifies a request, routes to specialised crews, adds an approval step, and resumes from persisted state.

## From the Sourangshu Pal LangChain Tutorials

### 22. Document Ingestion Pipeline
**Guide:** [LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md](../01-foundations-agents/LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md)  
**Deliverable:** Load PDF, CSV and JSON sources (use `lazy_load` for large files), keep `source`/`page` metadata, compare two splitters with and without overlap, and index into Chroma.

### 23. Multi-Source Research RAG
**Guide:** [External retrievers §7](../01-foundations-agents/LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md#7-external-index-retrievers)  
**Deliverable:** An LCEL RAG chain over Wikipedia and arXiv with `RunnableParallel`, merged and deduplicated context, source citations, error handling and caching.

### 24. Approval-Gated Store Assistant
**Guide:** [LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md](../03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md)  
**Deliverable:** A `create_agent` assistant with product lookup, a safe AST calculator, `HumanInTheLoopMiddleware` on a notification tool, approve/edit/reject on the same thread, and a structured summary.

### 25. Deep Research Agent
**Guide:** [Deep Agents §8](../03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md#8-deep-agents)  
**Deliverable:** A deep agent that plans with todos, writes intermediate notes to its virtual filesystem, delegates a subtask to a subagent, and returns a structured brief; compare cost and steps with plain `create_agent`.

### 26. LangChain Interview Drill
**Guide:** [DEBUGGING-SCENARIOS.md — Part E](DEBUGGING-SCENARIOS.md#part-e--langchain-questions-from-the-sourangshu-pal-krish-naik-academy-tutorials)  
**Deliverable:** Answer Q55–Q76 out loud and fix scenarios S34–S43, writing root cause → fix for each.
