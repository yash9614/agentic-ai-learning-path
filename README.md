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
| [07-mcp-integration/A2A-AND-MCP-INTEROPERABILITY.md](07-mcp-integration/A2A-AND-MCP-INTEROPERABILITY.md) | **New:** Agent2Agent protocol, Agent Cards, MCP + A2A patterns |
| [06-workflows-and-routing/AGENT-SECURITY-AND-RELIABILITY.md](06-workflows-and-routing/AGENT-SECURITY-AND-RELIABILITY.md) | **New:** OWASP Agentic Top 10, tool misuse, memory poisoning, defenses |
| [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part C](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-c--langchain--agentic-questions-from-the-telusko-course) | Interview questions + Spot-the-Bug scenarios |
| [04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md](04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md) | Embeddings, distance metrics, vector indexes, chunking, MMR, query transforms (with Groq/HF drop-ins) |
| [04-agentic-rag/PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md](04-agentic-rag/PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md) | Hybrid BM25 + Dense + RRF, metadata filters, reranking, citation verification, Corrective/Adaptive RAG, eval metrics |
| [04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md](04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md) | Postgres + pgvector 4-table architecture, pre-retrieval SQL RBAC, versioning, freshness, audit log, PII & injection defense |
| [06-workflows-and-routing/LANGGRAPH-ADVANCED-AND-FINAL-PROJECT.md](06-workflows-and-routing/LANGGRAPH-ADVANCED-AND-FINAL-PROJECT.md) | 21 LangGraph agent patterns (streaming, HITL, supervisor, handoffs, map-reduce) + Meal Planner Kitchen Team capstone |
| [07-mcp-integration/MCP-SERVER-CLIENT-AND-SUPPORT-APP.md](07-mcp-integration/MCP-SERVER-CLIENT-AND-SUPPORT-APP.md) | FastMCP (`stdio` & Streamable HTTP), auth, notifications, and role-based MCP Support App |
| [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part D](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-d--rag--enterprise-rag-questions-from-the-telusko-course) | RAG & Enterprise RAG interview questions (Q43–Q54) + Spot-the-Bug scenarios (S29–S33) |
| [scripts/verify_rag_concepts.py](scripts/verify_rag_concepts.py) | Offline Python verification script (zero API keys) for RAG math, BM25+RRF, eval metrics, citations, RBAC & PII |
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

## LangChain Materials from the Sourangshu Pal (Krish Naik Academy) Tutorials

Guides from [sourangshupal/genai-langchain-tutorials](https://github.com/sourangshupal/genai-langchain-tutorials):

| Guide | Topic |
|-------|-------|
| [01-foundations-agents/LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md](01-foundations-agents/LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md) | Package layout, Documents & metadata, Runnable interface, `RunnablePassthrough`/`RunnableParallel`, document loaders, splitters, vector stores, arXiv/Wikipedia/Tavily retrievers, local Ollama RAG |
| [03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md](03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md) | Agent evolution, legacy ReAct vs tool calling, safe calculator tools, structured output, memory, HITL & summarization middleware, agent architectures, Deep Agents |
| [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part E](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-e--langchain-questions-from-the-sourangshu-pal-krish-naik-academy-tutorials) | LangChain interview questions Q55–Q76 + Spot-the-Bug scenarios S34–S43 |
| [reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md](reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md) | Source-to-guide mapping and pitfalls |

---

## Bootcamp Course-Dump Deep Dives (Unexplored Advanced RAG, Guardrails & LLM Gateway)

Guides synthesized from the unexplored modules of `Ultimate-gar-Bootcamp-Using-angchain-angGraph-Lngsmith` and `D-Downloads-sagenic-ri-btcamp-with-alngjraph-and-raghen`:

| Guide | Topic |
|-------|-------|
| [04-agentic-rag/VECTORLESS-CAG-AND-GRAPHRAG.md](04-agentic-rag/VECTORLESS-CAG-AND-GRAPHRAG.md) | Vectorless RAG (PageIndex ToC tree search), Cache-Augmented Generation (KV/prompt cache + RBAC/TTL semantic cache), GraphRAG (Neo4j + Few-Shot Cypher + Groq) |
| [04-agentic-rag/AUTONOMOUS-AND-MULTIMODAL-RAG.md](04-agentic-rag/AUTONOMOUS-AND-MULTIMODAL-RAG.md) | CoT RAG, Self-Reflection, Query Decomposition, Iterative Retrieval, Multi-Source Synthesis, Multi-Agent RAG, Persistent RAG Memory, Multimodal PDF+CLIP RAG |
| [06-workflows-and-routing/GUARDRAILS-LLM-GATEWAY-AND-BOOTCAMP-APPS.md](06-workflows-and-routing/GUARDRAILS-LLM-GATEWAY-AND-BOOTCAMP-APPS.md) | Layered Guardrails (`PIIMiddleware`, `ContentFilterMiddleware`), LiteLLM Gateway (fallbacks, complexity routing, observability), LangGraph Studio & modular app blueprints |
| [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part F](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-f--bootcamp-advanced-rag-guardrails--llm-gateway-questions) | Advanced RAG, Guardrails & LLM Gateway interview questions (Q77–Q90) + Spot-the-Bug scenarios (S44–S49) |
| [scripts/verify_advanced_rag_patterns.py](scripts/verify_advanced_rag_patterns.py) | Offline Python verification script (zero API keys) for PageIndex, CAG, GraphRAG, Iterative Reflection, Guardrails & LLM Gateway |
| [reference/ULTIMATE-RAG-BOOTCAMP-DUMP.md](reference/ULTIMATE-RAG-BOOTCAMP-DUMP.md) | Source-to-guide mapping for both bootcamp dumps |

---

## Bootcamp Course-Dump Round 3 (Evaluation, HITL State, Workflows & Agent Harnesses)

| Guide | Topic |
|-------|-------|
| [04-agentic-rag/LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md](04-agentic-rag/LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md) | LangSmith datasets & LLM-as-judge evaluators, four RAG judges, vector store vs vector database, Pinecone/Astra DB/FAISS/Chroma/InMemory, semantic chunking |
| [05-human-in-the-loop/HITL-STATE-TIME-TRAVEL-AND-STREAMING.md](05-human-in-the-loop/HITL-STATE-TIME-TRAVEL-AND-STREAMING.md) | Breakpoints, state inspection, `update_state`, time travel, streaming modes |
| [06-workflows-and-routing/WORKFLOW-PATTERNS-CLAUDE-CODE-AND-TOOL-SERVING.md](06-workflows-and-routing/WORKFLOW-PATTERNS-CLAUDE-CODE-AND-TOOL-SERVING.md) | Five workflow patterns, Claude Code skills/subagents/hooks/plugins, MCP multi-transport, LangServe |
| [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part G](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-g--bootcamp-evaluation-hitl-state-workflows-vector-stores--agent-harness-questions) | Interview questions Q91–Q112 + Spot-the-Bug scenarios S50–S57 |
| [scripts/verify_bootcamp_round3.py](scripts/verify_bootcamp_round3.py) | Offline verification script for round 3 patterns |

## Bootcamp Course-Dump Round 4 (Query Transforms, Retrieval Strategies, Corrective/Adaptive RAG, Memory & State Schemas)

- [Query Transforms & Retrieval Strategies](04-agentic-rag/QUERY-TRANSFORMS-AND-RETRIEVAL-STRATEGIES.md) — query expansion, query decomposition, HyDE (`HypotheticalDocumentEmbedder`), hybrid dense + BM25 with `EnsembleRetriever` weights, LLM listwise reranking, MMR parameters, and the end-to-end RAG project with a ReAct responder.
- [Corrective, Adaptive & Agentic RAG Graphs](04-agentic-rag/CORRECTIVE-ADAPTIVE-AGENTIC-RAG-GRAPHS.md) — structured graders, the Corrective RAG web-search fallback, the Adaptive RAG router and self-correction loop, and tool-calling Agentic RAG with grading and rewrite.
- [Conversation Memory & State Schemas](02-langgraph-basics/CONVERSATION-MEMORY-AND-STATE-SCHEMAS.md) — `RunnableWithMessageHistory`, `trim_messages`, RAG with persistent memory (`MemorySaver`, `thread_id`), TypedDict vs dataclass vs Pydantic state, and AI News pipeline notes.
- [Customizing LLMs, RAG Phases & Agents vs Agentic AI](01-foundations-agents/CUSTOMIZATION-RAG-PHASES-AND-AGENTIC-AI.md) — prompt engineering vs fine-tuning vs RAG, the three RAG phases, and AI agents vs agentic AI.
- Interview questions: [Part H — Q113–Q138 & S58–S67](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-h--bootcamp-query-transforms-retrieval-strategies-correctiveadaptive-rag-memory--state-schemas). Offline checks: `python3 scripts/verify_bootcamp_round4.py`.
