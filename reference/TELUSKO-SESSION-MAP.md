# Telusko Course Session Map

Maps session folders in [telusko-aliens/agentic-ai-engineering-with-python](https://github.com/telusko-aliens/agentic-ai-engineering-with-python) to the stages in this learning path.

Last synced with course repo: **18 Dec 2026** (detailed notes key concepts added).

## Stage Mapping

| Learning Path Stage | Telusko Session Folders | Key Topics |
|---------------------|-------------------------|------------|
| **01 Foundations** | `Calling Your First LLM`, `Python Gaps for AI`, `Data Modeling with Pydantic` | First LLM calls, uv, structured output, agent mindset |
| **02 LangGraph Basics** | `Getting Started with LangGraph 17-10-2026`, `Types of Graphs 18-10-2026`, `Types of Graphs (Part - 2/3/4)`, `Advance LangGraph 14-11-2026`, `Advance LangGraph (part - 2) 15-11-2026` | State/nodes/edges, parallel, loops, reducers, subgraphs, memory, Commands, Send, dynamic nodes |
| **03 ReAct & Tools** | `LangChain Tools and Agents`, `Tool Calling (Part-2)`, `Advance LangGraph (part - 2) 15-11-2026/agents`, `Agents in Langgraph 21-11-2026/agents` | Tools, agents, recursion, streaming modes, memory, human approval, plan-and-execute, supervisor, handoffs, deep agents |
| **04 Agentic RAG** | `Embeddings and Vector Stores 26-09-2026`, `RAG Fundamentals and Production Techniques 27-09-2026`, `RAG Evaluation and Production Techniques 03-10-2026`, `Building a Complete RAG Application 04-10-2026`, `Secure Enterprise RAG Assistant 10-10-2026` | Chunking, hybrid search, rerank, corrective/adaptive, evaluation, citations |
| **05 HITL** | `Types of Graphs (Part - 2) 31-10-2026`, `Types of Graphs (Part - 3) 01-11-2026`, `Types of Graphs (Part - 4) 07-11-2026` (programs 16–23, 29) | Interrupts, parallel interrupts, tool interrupts, SQLite checkpoints |
| **06 Workflows** | Advance LangGraph folders + `Agents in Langgraph 21-11-2026` (supervisor, handoffs, orchestrator-workers, deep agent) + CrewAI sessions | Subgraphs, dynamic routing, Commands, Send/map-reduce, multi-agent patterns, CrewAI crews & flows |
| **07 MCP** | `MCP (Part - 2/3/4)`, `Building a Support App with MCP 11-10-2026` | FastMCP, streamable HTTP, server/client, support app |
| **08 Projects** | All of the above + `Agentic AI Final Project 22-11-2026` + `CrewAI Project 13-12-2026` | Meal Planner Kitchen Team + full-stack CrewAI support assistant |

## Later Modules (not yet in repo as full folders)

- A2A interoperability details (part of M7)
- Security & reliability (M8) — see new guide
- Evaluation & observability (M9)
- Production APIs & UI (M10)
- Cloud deployment (M11)
- FDE Capstone (M12)

## Guides Added for Untouched / High-Priority Concepts

- [A2A Protocol & MCP Interoperability](../07-mcp-integration/A2A-AND-MCP-INTEROPERABILITY.md)
- [Agent Security & Reliability](../06-workflows-and-routing/AGENT-SECURITY-AND-RELIABILITY.md)

## Existing LangChain, Middleware & CrewAI Guides

- [LangChain Core Building Blocks](../01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md)
- [LangChain Tools, create_agent & Middleware](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md)
- [CrewAI Crews & Flows](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md)
- [Source mapping](TELUSKO-AGENTIC-EXTRACT.md)

Update this file when new session folders appear in the course repo.

## Newest Sessions (19–20 Dec 2026)

| Session folder | Covered in |
|----------------|------------|
| `MCP & A2A Connecting Agents to Tools and to Each Other 19-12-2026` | [MCP Resources, Subscriptions & A2A Security](../07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md) |
| `AI Evaluation & LangSmith 20-12-2026` (A2A API-key authentication and per-skill scopes) | [MCP Resources, Subscriptions & A2A Security](../07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md) |
| `CrewAI Project 13-12-2026` (refund rules + admin approval) | [Production Approvals & Deterministic Business Rules](../06-workflows-and-routing/PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md) |
