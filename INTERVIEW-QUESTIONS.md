# Interview Questions — Agentic AI

Practice these out loud. Draw the graph when possible.

## Industry Practices (Recommended Start)

**[reference/INDUSTRY-AGENTIC-PRACTICES.md](reference/INDUSTRY-AGENTIC-PRACTICES.md)** — Distilled industry practices and strong interview answers covering:
- Agent design patterns that matter
- Production concerns (cost, reliability, observability, safety)
- MCP & A2A
- Evaluation approaches
- Common interview questions with crisp answers

---

## Foundational
1. Difference between Generative AI and Agentic AI?
2. What is an agent? Core components?
3. Explain the ReAct pattern.
4. Why use LangGraph?

## LangGraph
5. What is a StateGraph?
6. How do conditional edges work?
7. How do reducers work when parallel nodes write the same field?
8. Subgraph as a node vs invoke — difference?
9. What is `Command`? Difference from a normal edge?
10. How does `Send` enable map-reduce?

## Tools & RAG
11. How does tool calling work?
12. Agentic RAG vs standard RAG?
13. Corrective RAG (CRAG) flow?
14. Name three RAGAS metrics and what they measure?
15. How do you prevent infinite agent loops?
16. Hybrid search (BM25 + dense + RRF) vs pure vector — when does it help?
17. If an answer is wrong, how do you tell whether the failure is retrieval or generation?
18. How do you keep the vector index current when source documents change?

## Multi-Agent & Production
19. Supervisor vs handoffs — when to use each?
20. Human-in-the-loop: when and how (including parallel interrupts)?
21. Short-term vs long-term memory isolation?
22. What is MCP and why use it?
23. How do you add observability and control cost/latency?

## Advanced
24. Parent-child chunking — when does it help?
25. GraphRAG multi-hop vs standard vector RAG?
26. LoRA/QLoRA vs full fine-tuning trade-offs?
27. What is Reciprocal Rank Fusion and how does it combine dense and sparse results?

---

Full bank (including project-specific questions) is in [08-projects-and-interview/INTERVIEW-QUESTIONS.md](08-projects-and-interview/INTERVIEW-QUESTIONS.md).

Production pipeline details: [reference/PRODUCTION-RAG-PIPELINE.md](reference/PRODUCTION-RAG-PIPELINE.md).

## Answered Questions & Debugging Scenarios

- [08-projects-and-interview/DEBUGGING-SCENARIOS.md](08-projects-and-interview/DEBUGGING-SCENARIOS.md) — 24 answered agent questions + 18 Spot-the-Bug scenarios from reference projects.
- [08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md](08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md) — diagrams and decision tables.

- [DEBUGGING-SCENARIOS.md — Part C](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-c--langchain--agentic-questions-from-the-telusko-course) — LangChain, middleware and CrewAI questions (Q25–Q42) + scenarios S19–S28.

## From the Sourangshu Pal (Krish Naik Academy) LangChain Tutorials

Answered questions Q55–Q76 (Runnables, loaders, splitters, vector stores, external retrievers, legacy ReAct vs tool calling, `create_agent` memory and structured output, HITL and summarization middleware, Deep Agents, fusion/reranking/query transforms, RAGAS) and Spot-the-Bug scenarios S34–S43: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part E](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-e--langchain-questions-from-the-sourangshu-pal-krish-naik-academy-tutorials). Source mapping: [reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md](reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md).

## From the Bootcamp Course Dumps (Rounds 2 & 3)

- Round 2 — answered questions Q77–Q90 + scenarios S44–S49: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part F](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-f--bootcamp-advanced-rag-guardrails--llm-gateway-questions).
- Round 3 — answered questions Q91–Q112 + scenarios S50–S57: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part G](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-g--bootcamp-evaluation-hitl-state-workflows-vector-stores--agent-harness-questions).

- Round 4 — answered questions Q113–Q138 (query expansion, decomposition, HyDE, hybrid `EnsembleRetriever` weights, LLM listwise reranking, MMR parameters, Corrective / Adaptive / Agentic RAG graphs, `RunnableWithMessageHistory`, `trim_messages`, persistent RAG memory, TypedDict vs dataclass vs Pydantic state) + Spot-the-Bug scenarios S58–S67: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part H](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-h--bootcamp-query-transforms-retrieval-strategies-correctiveadaptive-rag-memory--state-schemas).

- Telusko MCP & A2A sessions + production approvals — answered questions Q163–Q192 (MCP tools/resources/prompts, resource subscriptions, A2A server/client anatomy, Agent Card security schemes, hashed API keys, per-skill scopes, 401 vs `REJECTED`, deterministic refund rules, asynchronous human approval, row locks and re-validation) + Spot-the-Bug scenarios S98–S109: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part I](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-i--mcp-prompts-resources--subscriptions-a2a-agents-a2a-authentication--production-approvals).

- Telusko Parts 33 & 34 session notes — answered questions Q193–Q222 (LLM observability: project/trace/run, tracing vs monitoring, P50 vs P99, cost multipliers, alerts, model-migration playground, trace privacy; MCP client discovery asymmetries, subscription debugging, A2A capabilities vs skills, event stream, orchestrator grounding, reviewer models) + Spot-the-Bug scenarios S110–S119: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part J](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-j--llm-observability-tracing--monitoring-and-mcp--a2a-integration-debugging).

- Code labs & production patterns — answered questions Q223–Q254 (MCP subscription and client code reading, A2A auth middleware and scopes, deterministic refund rules, locked and idempotent approvals, LangGraph `interrupt()`/`Command(resume=...)`, tracing and evaluators, percentiles, fallback chains, system design) + Spot-the-Bug scenarios S120–S131 with code: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part K](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-k--code-reading-production-patterns--system-design-code-labs-for-mcp-a2a-approvals-hitl--observability).

- Review gaps — answered questions Q255–Q286 (LangGraph reducers, `Send`, subgraphs, `Command`, checkpointers, streaming; CrewAI processes and Groq config; OpenAI Agents SDK handoffs, guardrails, sessions, tracing; RAGAS metrics and judges; pgvector filters and HNSW; LCEL migration) + Spot-the-Bug scenarios S132–S143 with code: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part L](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-l--review-gaps-langgraph-mechanics-crewai-openai-agents-sdk-ragas-pgvector--lcel-migration).

- Course code sessions 33–34 — short answers Q287–Q298 (MCP tools vs resources vs prompts, subscriptions and the low-level server, MCP vs A2A trade-offs, authentication vs authorization, public agent card, REJECTED vs error, P50 vs P99, retry/tool-loop cost, what LangSmith sees, SHA-256 vs password hashes, message-text authorization, stdio vs HTTP): [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part M](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-m--course-code-mcp-primitives-a2a-a2a-security--langsmith-sessions-3334).
- CrewAI crews, Flows and the LangGraph comparison — short answers Q299–Q306 (Crew vs Flow, hierarchical going wrong, guardrail retries, `@persist` resume vs fork, why Flows over one crew, CrewAI vs LangGraph, cost control, `@human_feedback` vs `handle_turn()`): [DEBUGGING-SCENARIOS.md — Part N](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-n--crewai-crews-flows--langgraph-comparison).
- JPMorgan Chase Applied AI/ML Engineer interview set (reported, not official): 19 questions across technical ML/DL, applied AI system design, and hiring-manager rounds, with detailed answers, financial-services examples and diagrams: [08-projects-and-interview/JPMORGAN-APPLIED-AI-ML-INTERVIEW.md](08-projects-and-interview/JPMORGAN-APPLIED-AI-ML-INTERVIEW.md).
- Wipro AI/ML Engineer interview set (reported, not official): 24 questions across technical Python & AI/ML, GenAI/RAG and coding, and client/managerial rounds, with detailed answers, client-delivery examples and diagrams: [08-projects-and-interview/WIPRO-AI-ML-INTERVIEW.md](08-projects-and-interview/WIPRO-AI-ML-INTERVIEW.md).
- TCS Applied AI Engineer interview set (reported, not official): 16 questions covering Transformers, RAG vs fine-tuning, chunking, LangGraph state, FastAPI auth, sampling, enterprise RAG access control, retrieval evaluation, LangChain vs LangGraph, agentic workflows, Excel RAG, vector DB updates, hallucinations, MCP, latency/scalability, and production monitoring, with short answers and module links: [08-projects-and-interview/TCS-APPLIED-AI-ENGINEER-INTERVIEW.md](08-projects-and-interview/TCS-APPLIED-AI-ENGINEER-INTERVIEW.md).
- Codebasics LangGraph interview set: 8 questions mapped to answers, with 3 new detailed answers (deterministic order totals, LangSmith latency debugging, customer-support agent design) and 3 expanded answers: [08-projects-and-interview/CODEBASICS-LANGGRAPH-INTERVIEW.md](08-projects-and-interview/CODEBASICS-LANGGRAPH-INTERVIEW.md).
