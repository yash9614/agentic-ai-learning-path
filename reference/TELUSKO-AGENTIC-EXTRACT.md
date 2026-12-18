# Telusko Agentic AI Engineering — LangChain & Agentic Extract

Source: [telusko-aliens/agentic-ai-engineering-with-python](https://github.com/telusko-aliens/agentic-ai-engineering-with-python). Session-to-stage overview: [TELUSKO-SESSION-MAP.md](TELUSKO-SESSION-MAP.md).

This extract focuses on the **LangChain, tool calling, middleware and CrewAI** sessions and maps them to guides in this repo. Only placeholder values appear in the reference `.env.example` files; nothing secret is copied here.

## Mapping

| Reference session / files | Concept | Guide in this repo |
|---------------------------|---------|--------------------|
| `Getting Started with LangChain 23-08-2026` (`telusko-app1/2`, `telusko-lc`, `telusko-lcm`) | Raw HTTP vs SDK vs LangChain; messages, usage metadata, multi-turn history | [LangChain Core Building Blocks §1–2](../01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md#1-three-ways-to-call-a-model) |
| `Getting Started with LangChain Part-2 29-08-2026` (`prompt-template`, `output-parser`, `lcel_pipe`, `hf-demo`, `ollama-demo`, `telusko-image`) | Prompt templates, parsers, LCEL `|`, Hugging Face and Ollama models, image input | [§3–8](../01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md#3-prompt-templates) |
| `Data Modeling with Pydantic` | Models, fields, validators, nested models, serialization | [§9](../01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md#9-pydantic-for-reliable-agent-data) |
| `LangChain Tools and Agents 30-08-2026` (`why-tool`, `first-tool`, `llm-tool`, `tool-in-val`, `stream-demo`, `imagegen`) | Why tools, `@tool`, `bind_tools`, input validation, streaming | [LangChain Tools, create_agent & Middleware §1–3](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md#1-why-tools) |
| `Tool Calling (Part-2) 05-09-2026` (`llm-tool`, `tool_calling_loop`, `agent_too_loop`, `moretool-agent`, `agent-tool-memory`, `stream-agent-work`, `tool-agent-project`) | Manual loop vs `create_agent`, multi-tool agents, memory by `thread_id`, streaming steps, structured output | [§4–8](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md#4-the-manual-tool-calling-loop) |
| `Agent Middleware 06-09-2026` | Hooks, dynamic model/prompt/tool middleware, summarisation, tool retry | [§9](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md#9-agent-middleware) |
| `Agent Middleware (Part - 2) 12-09-2026` | Custom state middleware, PII middleware | [§9](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md#custom-state) |
| `CrewAI Fundamentals 27-11-2026`, `CrewAI Advanced 29-11-2026` | Agents, tasks, crews, processes, tools, delegation, hierarchical managers, guardrails, structured output | [CrewAI Crews & Flows §1–4](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md#1-core-building-blocks) |
| `CrewAI Class 06-12-2026` | Memory, knowledge sources, RAG tool, education advisor mini project | [§5](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md#5-memory-and-knowledge) |
| `CrewAI Flows 12-12-2026` | `@start`, `@listen`, `@router`, `and_`/`or_`, state, crews in flows, HITL, persistence | [§6](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md#6-crewai-flows) |
| `CrewAI Project 13-12-2026` | Full-stack support assistant: FastAPI + CrewAI flow + pgvector + React | [§7](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md#7-full-stack-crewai-support-project) |
| All of the above | Questions Q25–Q42 and scenarios S19–S28; diagrams and matrices | [Debugging Scenarios — Part C](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-c--langchain--agentic-questions-from-the-telusko-course) · [Diagrams & Decision Matrices](../08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md#from-the-telusko-course-langchain-middleware--crewai) |

The LangGraph, RAG, MCP and final-project sessions were already mapped in the session map and stage READMEs.

## Reference issues worth remembering

- `tool_calling_loop.py`: `step += 1` sits after the loop; a `|n` typo instead of `\n` in a print.
- `CrewAI Flows/agentic25sstate.py`: imports and classes pasted twice; `quanity` typo in the first copy.
- CrewAI HITL demos use blocking console `input()`.
- `MCP (Part - 4)/07_authentication` uses demo client secrets such as `reader-secret` hardcoded in code — fine for a demo, never for production.

---

## RAG, MCP Support App, Advanced LangGraph & Final Project Mapping

| Telusko Session Folder(s) | Core Topics Extracted | Guide in This Repo |
|---------------------------|-----------------------|--------------------|
| `Embeddings and Vector Stores 26-09-2026`, `RAG Fundamentals and Production Techniques 27-09-2026` | Embeddings, cosine/dot/L2 math, Matryoshka dims, HNSW/IVF, Chroma, chunking, MMR, query rewriting, Multi-Query, Groq/HF drop-ins | [RAG Fundamentals, Embeddings & Chunking](../04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md) |
| `RAG Evaluation and Production Techniques 03-10-2026`, `Building a Complete RAG Application 04-10-2026` | BM25 + Dense + RRF hybrid search, metadata self-querying, reranking, deterministic citation verification, Adaptive & Corrective RAG, Precision@k/Recall@k/MRR/NDCG@k, RAGAS & A/B eval harness | [Production RAG: Hybrid, Rerank & Eval](../04-agentic-rag/PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md) |
| `Secure Enterprise RAG Assistant 10-10-2026` | Single-DB Postgres + pgvector (4 tables), pre-retrieval SQL RBAC, document versioning & content-hash dedup, freshness/superseded warnings, audit log, PII & injection defense | [Secure Enterprise RAG Architecture](../04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md) |
| `MCP (Part - 2/3/4)`, `Building a Support App with MCP 11-10-2026` | FastMCP `stdio` vs Streamable HTTP, sessions, notifications, error handling, auth, GitHub MCP, role-based Support App | [MCP Server, Client & Support App](../07-mcp-integration/MCP-SERVER-CLIENT-AND-SUPPORT-APP.md) |
| `Advance LangGraph (Parts 1–2)`, `Agents in Langgraph 21-11-2026`, `Agentic AI Final Project 22-11-2026` | 21 progressive LangGraph agent patterns + Meal Planner Kitchen Team capstone (supervisor + pgvector RAG + MCP + Postgres memory) | [Advanced LangGraph & Final Project](../06-workflows-and-routing/LANGGRAPH-ADVANCED-AND-FINAL-PROJECT.md) |
| All RAG Modules | Questions Q43–Q54, scenarios S29–S33, RAG decision matrices, offline Python verification script | [Debugging Scenarios — Part D](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-d--rag--enterprise-rag-questions-from-the-telusko-course) · [Diagrams & Decision Matrices](../08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md#rag--open-weight-stack-decision-matrices-from-telusko-rag-modules) · [`scripts/verify_rag_concepts.py`](../scripts/verify_rag_concepts.py) |
