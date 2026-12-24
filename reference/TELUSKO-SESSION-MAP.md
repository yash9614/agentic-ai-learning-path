# Telusko Course Session Map

Maps session folders in [telusko-aliens/agentic-ai-engineering-with-python](https://github.com/telusko-aliens/agentic-ai-engineering-with-python) to the stages in this learning path.

Last synced with course repo: **18 Dec 2026** (detailed notes key concepts added); sessions 33–34 (19–20 Dec 2026) mapped below.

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

## Sessions 33–34 (course code, guides and examples)

| Session | Course projects | Notes | Runnable code | Guides |
|---|---|---|---|---|
| 33: `MCP & A2A Connecting Agents to Tools and to Each Other 19-12-2026` | `MCP_Project`, `A2A_Project` | [Part 33 notes](../07-mcp-integration/notes/TELUSKO-Part-33-MCP-Prompts-Resources-Subscriptions-A2A.md) | [examples/course-mcp-project](../examples/course-mcp-project/README.md), [examples/course-a2a-project](../examples/course-a2a-project/README.md) | [MCP prompts, resources, subscriptions](../07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md), [A2A and MCP interoperability](../07-mcp-integration/A2A-AND-MCP-INTEROPERABILITY.md) |
| 34: `AI Evaluation & LangSmith 20-12-2026` | `a2a_auth_project` (A2A auth); no LangSmith code was published | [Part 34 notes](../07-mcp-integration/notes/TELUSKO-Part-34-A2A-Auth-and-LangSmith.md) | [examples/course-a2a-auth-project](../examples/course-a2a-auth-project/README.md), [examples/langsmith-rag-eval](../examples/langsmith-rag-eval/README.md) (built for this repo) | [A2A security](../07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md#4-securing-an-a2a-agent-api-keys-agent-card-security-schemes-per-skill-scopes), [LangSmith guide](../06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md#14-langsmith-in-practice-the-canonical-rag-demo-datasets-experiments-studio) |

Corrections applied to the course material: SHA-256 suits long random API keys but is not password storage; authorization is checked per action, not by `startswith("book")`; subscriptions use the public low-level server instead of `mcp._mcp_server`; "no code change" tracing applies to LangChain/LangGraph only; LangGraph Studio works for your own graph via `langgraph dev`.

## CrewAI depth (support-triage demo)

| Topic | Runnable code | Guide |
|---|---|---|
| CrewAI crews and Flows (`@CrewBase` + YAML, guardrails, `@persist` resume vs fork, human feedback, conversational flows) and the same router in LangGraph | [examples/crewai-support-triage](../examples/crewai-support-triage/README.md) | [CrewAI Crews & Flows, sections 10–18](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md#10-project-structure-crewai-create-crewbase-and-yaml) |
