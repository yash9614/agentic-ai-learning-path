# Must-Do Projects

Complete these in order. Highest interview ROI first.

## Core Agentic Sequence

1. **Simple State Graph** — Conditional edge. Source: Telusko programs 1–6.
2. **Parallel + Reducer** — Fan-out that merges. Source: Telusko 7, 11–15.
3. **ReAct Tool Agent** — 2+ tools, stops correctly. Source: Telusko agents project.
4. **Agentic / Corrective RAG** — Grade → rewrite → re-retrieve.  
   **Production upgrade:** Hybrid search (dense + BM25 + RRF) + rerank + citations + evaluation (Hit@K + Faithfulness). See [reference/PRODUCTION-RAG-PIPELINE.md](reference/PRODUCTION-RAG-PIPELINE.md).
5. **Human-in-the-Loop** — Approval gate with SqliteSaver. Source: Telusko 16–23.
6. **Subgraph** — Parent that embeds or invokes a subgraph.
7. **Routing Agent** — Vector DB vs web search.
8. **MCP Agent** — Tools via MCP.
9. **Memory + Streaming** — Checkpointer + streaming modes.
10. **Telusko Final Project** — Multi-agent supervisor + RAG (pgvector) + MCP + Postgres memory + FastAPI.

## From bode_casics_aigen (Practical Projects)

These are high-ROI practical builds from the Codebasics dump. See [reference/BODE-CASICS-AIGEN-EXTRACT.md](reference/BODE-CASICS-AIGEN-EXTRACT.md) for details and original code.

| Priority | Project | Tech | Why |
|----------|---------|------|-----|
| **Must** | E-commerce Chatbot | Streamlit + Llama 3.3 (Groq) + semantic router (FAQ vs SQL) | Intent routing + structured queries |
| **Must** | HR Assist / Leave MCP Server | MCP server + Claude Desktop + uv + email tools | Real MCP tools |
| **High** | CrewAI Marketing / Email Crew | CrewAI + tools + YAML + memory | Multi-agent collaboration |
| **High** | LangGraph Crash Course sequence | LangGraph + LangSmith (tool agent + HITL) | Fast fundamentals |
| **Medium** | Travel Assistant | Agent + tools | Practical assistant |

Full details and sources: [08-projects-and-interview/MUST-DO-PROJECTS.md](08-projects-and-interview/MUST-DO-PROJECTS.md).

External high-ROI: [reference/5-STAR-MUST-DOS.md](reference/5-STAR-MUST-DOS.md).

## From Nrish_Karik_SataDience (Practical Agent Builds)

| Priority | Project | Tech | Guide |
|----------|---------|------|-------|
| **High** | CoT tool-calling agent from scratch | OpenAI SDK + Pydantic | [From-Scratch Tool Agent](03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md) |
| **High** | LangGraph chatbot with MongoDB checkpointing | LangGraph + MongoDB | [State, Routing & Checkpointing](02-langgraph-basics/STATE-ROUTING-CHECKPOINTING.md) |
| **Medium** | Queued RAG / agent API | FastAPI + RQ + Qdrant | [Retrieval Tools & Queued RAG](04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md) |
| **High** | Long-term memory agent | mem0 + Qdrant | [Memory, Voice & Session State](06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md) |
| **Medium** | Voice agent with tools | STT + LLM tools + TTS | [Memory, Voice & Session State](06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md#4-voice-agents-voice_agent) |

Details: [08-projects-and-interview/MUST-DO-PROJECTS.md](08-projects-and-interview/MUST-DO-PROJECTS.md#from-nrish_karik_satadience-practical-agent-builds).

## From the Telusko LangChain & CrewAI Sessions

| Priority | Project | Tech | Guide |
|----------|---------|------|-------|
| **High** | Support agent with `create_agent` | LangChain agents + tools + checkpointer | [LangChain Tools, create_agent & Middleware](03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md) |
| **High** | Middleware hardening | LangChain middleware | [Middleware §9](03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md#9-agent-middleware) |
| **Medium** | LangChain chain basics | LCEL, prompts, parsers | [LangChain Core Building Blocks](01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md) |
| **High** | CrewAI flow with routing and persistence | CrewAI crews + flows | [CrewAI Crews & Flows](06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md) |

Details: [08-projects-and-interview/MUST-DO-PROJECTS.md](08-projects-and-interview/MUST-DO-PROJECTS.md#from-the-telusko-langchain--crewai-sessions).

## From the Sourangshu Pal LangChain Tutorials

| Priority | Project | Tech | Guide |
|----------|---------|------|-------|
| **Medium** | Document ingestion pipeline | Loaders (PDF, CSV, JSON) + splitters + metadata | [Runnables, Loaders & Retrievers](01-foundations-agents/LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md) |
| **Medium** | Multi-source research RAG | Wikipedia/arXiv/Tavily retrievers + `RunnableParallel` | [External retrievers §7](01-foundations-agents/LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md#7-external-index-retrievers) |
| **High** | Approval-gated store assistant | `create_agent` + HITL middleware + checkpointer + structured output | [Agents: ReAct to Deep Agents](03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md) |
| **Medium** | Deep research agent | `deepagents` planning, filesystem, subagents | [Deep Agents §8](03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md#8-deep-agents) |

Details: [08-projects-and-interview/MUST-DO-PROJECTS.md](08-projects-and-interview/MUST-DO-PROJECTS.md#from-the-sourangshu-pal-langchain-tutorials).
