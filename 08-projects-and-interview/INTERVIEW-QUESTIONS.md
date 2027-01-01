# Interview Question Bank — Agentic AI

## Foundational

1. Difference between Generative AI and Agentic AI?
2. What is an agent? What are its core components?
3. Explain the ReAct pattern with an example.
4. Why do we need frameworks like LangGraph?

## LangGraph Specific

5. What is a StateGraph?
6. How do conditional edges work?
7. How do you manage state in LangGraph?
8. How do you handle persistence and checkpoints?
9. What are common ways agents can fail in a graph?
10. What happens when parallel nodes write the same field? How do reducers work?
11. Difference between attaching a subgraph as a node vs calling it with invoke?
12. What is the difference between `Command(goto=...)` and a normal edge?
13. How does `Send` enable map-reduce style fan-out?
14. How do you create dynamic nodes or conditional edges?

## Tool Calling & RAG

15. How does tool calling work?
16. What is Agentic RAG? How is it different from standard RAG?
17. Explain Corrective RAG (CRAG) vs Self-RAG.
18. How do you evaluate an agentic system? (Name RAGAS metrics.)
19. How do you prevent infinite loops in agents?

## Multi-Agent & Frameworks

20. CrewAI sequential vs hierarchical?
21. What is a Deep Agent and when would you use it?
22. Difference between LangGraph, CrewAI, and Deep Agents?
23. What is a multi-agent supervisor pattern? How does the Head Chef route to specialists in the Meal Planner project?
24. How do agent handoffs work? When would you use them vs a pure supervisor?
25. Difference between orchestrator-worker and a simple ReAct loop?

## Production & Advanced

26. What is Human-in-the-Loop and when do you use it?
27. How do you handle two interrupts that fire in the same step?
28. Can an interrupt live inside a tool? When is that useful?
29. Why SQLite checkpointer over in-memory for production HITL?
30. What is MCP and why is it useful?
31. How would you add observability to an agent?
32. Difference between workflows and autonomous agents?
33. How do you control cost and latency in agent systems?
34. What guardrails would you put around a production agent?
35. How do you design least-privilege tools for a production agent (e.g., SQL + vector + API)?
36. Name three streaming modes in LangGraph and when you would use each (values, messages, debug, checkpoint, tasks).
37. How do short-term (checkpointer + thread_id) and long-term (store + user_id) memory differ? How do you keep them isolated per user?
38. In the Meal Planner Final Project, how is RAG (pgvector) combined with MCP tools and per-user store data under one supervisor?

## Project Streak Specific (Full-Stack Hybrid Patterns)

39. Explain the difference between calling tools directly vs exposing them via an MCP server. When would you choose each?
40. Walk through the request flow in the Travel Planning Agent when a user asks for today’s date and Kyoto tips (tool + RAG).
41. How does semantic routing work in the e-commerce assistant, and what are the trade-offs vs pure LLM classification?
42. Why use structured outputs (Pydantic + `parse`) instead of asking the model to return JSON and parsing it yourself?
43. What is the role of the dual path (Streamlit direct vs FastAPI + MCP) in project 00?
44. How would you make the Travel Planning Agent production-ready?

## entbappy Projects (Multi-Agent + Agentic RAG)

45. In an enterprise IT support copilot, why grade private knowledge-base evidence before falling back to web search? How do you avoid infinite rewrite loops?
46. How would you add input guardrails before a multi-agent supervisor graph runs?
47. Where would you place a HITL approval gate in a multi-agent travel planner (after draft plan vs after each specialist)?
48. How do you log decision paths (e.g. Router → KB → GOOD → Generate) for auditability in an agentic system?
49. Difference between agent isolation in the Meal Planner Final Project and the supervisor + MCP pattern in entbappy’s multi-agent system?

## From Python for Gen AI Handbook (Clean Extract)

50. Why use hybrid search (BM25 + dense vectors + RRF) instead of pure vector search?
51. What is parent-child / contextual chunking and when does it help retrieval?
52. How does a cyclic LangGraph StateGraph differ from a linear chain? Where do checkpoints fit?
53. Trade-offs of LoRA/QLoRA versus full fine-tuning for domain adaptation?
54. Name three RAGAS metrics and what each measures. How do you reduce judge bias?
55. What is semantic caching in a FastAPI + SSE setup and when does it save cost/latency?
56. How does GraphRAG (triples, multi-hop walks) differ from standard vector RAG?
57. What is PagedAttention in vLLM and why does it improve throughput?
58. What is test-time compute in reasoning models (o3 / R1) and how does it differ from standard inference?

**Practice tip:** Answer out loud. Draw the graph. Explain trade-offs.

## External interview banks

- Full curated set in this ecosystem: [makan_m/learning-concepts/15-interview-questions.md](https://github.com/yash9614/makan_m/blob/main/learning-concepts/15-interview-questions.md)
- Project Streak analysis + questions: [makan_m/learning-concepts/sources/project-streak-notes.md](https://github.com/yash9614/makan_m/blob/main/learning-concepts/sources/project-streak-notes.md)
- entbappy multi-agent and agentic RAG projects: [reference/ENTBAPPY-RESOURCES.md](../reference/ENTBAPPY-RESOURCES.md)
- Python for Gen AI clean concepts: [reference/PYTHON-FOR-GENAI-CONCEPTS.md](../reference/PYTHON-FOR-GENAI-CONCEPTS.md)
- Large AI Engineering cheat sheet (starred): [amitshekhariitbhu/ai-engineering-interview-questions](https://github.com/amitshekhariitbhu/ai-engineering-interview-questions)
- See also `reference/STARRED-AND-FORKED-RESOURCES.md` for more project and tutorial sources.

## From Nrish_Karik_SataDience (full-stack-ai-with-python + generative-ai-mastery)

Answered questions (24) and 18 Spot-the-Bug agent debugging scenarios: [DEBUGGING-SCENARIOS.md](DEBUGGING-SCENARIOS.md). Diagrams and decision matrices: [DIAGRAMS-AND-DECISION-MATRICES.md](DIAGRAMS-AND-DECISION-MATRICES.md). Source mapping: [reference/NRISH-AGENTIC-EXTRACT.md](../reference/NRISH-AGENTIC-EXTRACT.md).

## From the Telusko LangChain, Middleware & CrewAI Sessions

Questions Q25–Q42 and Spot-the-Bug scenarios S19–S28: [DEBUGGING-SCENARIOS.md — Part C](DEBUGGING-SCENARIOS.md#part-c--langchain--agentic-questions-from-the-telusko-course). Source mapping: [reference/TELUSKO-AGENTIC-EXTRACT.md](../reference/TELUSKO-AGENTIC-EXTRACT.md).

## From the Sourangshu Pal (Krish Naik Academy) LangChain Tutorials

Answered questions Q55–Q76 (Runnables, loaders, splitters, vector stores, external retrievers, legacy ReAct vs tool calling, `create_agent` memory and structured output, HITL and summarization middleware, Deep Agents, fusion/reranking/query transforms, RAGAS) and Spot-the-Bug scenarios S34–S43: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part E](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-e--langchain-questions-from-the-sourangshu-pal-krish-naik-academy-tutorials). Source mapping: [reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md](../reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md).


## From the Bootcamp Course Dumps (Rounds 2 & 3)

- Round 2 — answered questions Q77–Q90 (Vectorless RAG, CAG, GraphRAG, autonomous & multimodal RAG, guardrails, LLM gateways) + Spot-the-Bug scenarios S44–S49: [DEBUGGING-SCENARIOS.md — Part F](DEBUGGING-SCENARIOS.md#part-f--bootcamp-advanced-rag-guardrails--llm-gateway-questions).
- Round 3 — answered questions Q91–Q112 (LangSmith evaluation & LLM-as-judge, vector store vs vector database, retriever modes, semantic chunking, HITL breakpoints, `update_state`, time travel, streaming modes, the five workflow patterns, Claude Code harness building blocks, MCP transports, LiteLLM callback pitfall) + Spot-the-Bug scenarios S50–S57: [DEBUGGING-SCENARIOS.md — Part G](DEBUGGING-SCENARIOS.md#part-g--bootcamp-evaluation-hitl-state-workflows-vector-stores--agent-harness-questions).

- Round 4 — answered questions Q113–Q138 (query expansion, decomposition, HyDE, hybrid `EnsembleRetriever` weights, LLM listwise reranking, MMR parameters, Corrective / Adaptive / Agentic RAG graphs, `RunnableWithMessageHistory`, `trim_messages`, persistent RAG memory, TypedDict vs dataclass vs Pydantic state) + Spot-the-Bug scenarios S58–S67: [DEBUGGING-SCENARIOS.md — Part H](DEBUGGING-SCENARIOS.md#part-h--bootcamp-query-transforms-retrieval-strategies-correctiveadaptive-rag-memory--state-schemas).

## From Sourangshupal LangGraph 1.1.x Tutorials

139. What is the modern HITL pattern in LangGraph 1.x (`interrupt` + `Command(resume)`)?
140. Name three streaming modes and when you would use `messages` vs `updates`.
141. Difference between Supervisor and Swarm multi-agent patterns?
142. Why use a checkpointer instead of in-memory state for production agents?
143. What are pre/post model hooks or middleware used for?
144. How does node-level caching help in production?
145. Short-term (thread checkpointer) vs long-term (store) memory?
146. Why integrate LangSmith or Langfuse with a LangGraph app?
147. When would you wrap a compiled graph as a tool for another agent?
148. What industry practices reduce infinite loops and excess tool access?

**Source:** sourangshupal/langraph-tutorials (notebooks 01–13 + app examples).  
See [reference/SOURANGSHUPAL-LANGGRAPH-TUTORIALS-BEST-OF.md](../reference/SOURANGSHUPAL-LANGGRAPH-TUTORIALS-BEST-OF.md).

## LangChain RAG & Agents (genai-langchain-tutorials)

149. Walk through a LangChain RAG pipeline from documents to answer.
150. Why use chunk overlap when splitting text?
151. When would you add fusion retrieval and a reranker?
152. Difference between a LangChain chain and an agent?
153. Which RAGAS metrics focus on retrieval vs generation?
154. Why keep source metadata on chunks?
155. When is a local model (Ollama) useful in a LangChain RAG setup?

**Source:** sourangshupal/genai-langchain-tutorials.  
See [LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md](../03-react-and-tool-calling/LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md).

## LangChain Industry Practices

156. How would you improve a RAG system that returns irrelevant chunks?
157. What metadata do you store with each chunk and why?
158. How do you evaluate a RAG pipeline before shipping?
159. When do you use a chain vs an agent?
160. How do you control cost and latency in a production RAG agent?
161. What guardrails do you put around tool-calling agents?
162. How would you add citations to a LangChain RAG answer?

See [LANGCHAIN-INDUSTRY-PRACTICES-AND-PROJECTS.md](../03-react-and-tool-calling/LANGCHAIN-INDUSTRY-PRACTICES-AND-PROJECTS.md).

- Telusko MCP & A2A sessions + production approvals — answered questions Q163–Q192 (MCP tools/resources/prompts, resource subscriptions, A2A server/client anatomy, Agent Card security schemes, hashed API keys, per-skill scopes, 401 vs `REJECTED`, deterministic refund rules, asynchronous human approval, row locks and re-validation) + Spot-the-Bug scenarios S98–S109: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part I](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-i--mcp-prompts-resources--subscriptions-a2a-agents-a2a-authentication--production-approvals).

- Telusko Parts 33 & 34 session notes — answered questions Q193–Q222 (LLM observability: project/trace/run, tracing vs monitoring, P50 vs P99, cost multipliers, alerts, model-migration playground, trace privacy; MCP client discovery asymmetries, subscription debugging, A2A capabilities vs skills, event stream, orchestrator grounding, reviewer models) + Spot-the-Bug scenarios S110–S119: [DEBUGGING-SCENARIOS.md — Part J](DEBUGGING-SCENARIOS.md#part-j--llm-observability-tracing--monitoring-and-mcp--a2a-integration-debugging).

- Code labs & production patterns — answered questions Q223–Q254 (MCP subscription and client code reading, A2A auth middleware and scopes, deterministic refund rules, locked and idempotent approvals, LangGraph `interrupt()`/`Command(resume=...)`, tracing and evaluators, percentiles, fallback chains, system design) + Spot-the-Bug scenarios S120–S131 with code: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part K](DEBUGGING-SCENARIOS.md#part-k--code-reading-production-patterns--system-design-code-labs-for-mcp-a2a-approvals-hitl--observability).

- Review gaps — answered questions Q255–Q286 (LangGraph reducers, `Send`, subgraphs, `Command`, checkpointers, streaming; CrewAI processes and Groq config; OpenAI Agents SDK handoffs, guardrails, sessions, tracing; RAGAS metrics and judges; pgvector filters and HNSW; LCEL migration) + Spot-the-Bug scenarios S132–S143 with code: [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part L](DEBUGGING-SCENARIOS.md#part-l--review-gaps-langgraph-mechanics-crewai-openai-agents-sdk-ragas-pgvector--lcel-migration).

- Course code sessions 33–34 — short answers Q287–Q298 (MCP tools vs resources vs prompts, subscriptions and the low-level server, MCP vs A2A trade-offs, authentication vs authorization, public agent card, REJECTED vs error, P50 vs P99, retry/tool-loop cost, what LangSmith sees, SHA-256 vs password hashes, message-text authorization, stdio vs HTTP): [DEBUGGING-SCENARIOS.md — Part M](DEBUGGING-SCENARIOS.md#part-m--course-code-mcp-primitives-a2a-a2a-security--langsmith-sessions-3334).
- CrewAI crews, Flows and the LangGraph comparison — short answers Q299–Q306 (Crew vs Flow, hierarchical going wrong, guardrail retries, `@persist` resume vs fork, why Flows over one crew, CrewAI vs LangGraph, cost control, `@human_feedback` vs `handle_turn()`): [DEBUGGING-SCENARIOS.md — Part N](DEBUGGING-SCENARIOS.md#part-n--crewai-crews-flows--langgraph-comparison).
- JPMorgan Chase Applied AI/ML Engineer interview set (reported, not official): 19 questions across technical ML/DL, applied AI system design, and hiring-manager rounds, with detailed answers, financial-services examples and diagrams: [08-projects-and-interview/JPMORGAN-APPLIED-AI-ML-INTERVIEW.md](JPMORGAN-APPLIED-AI-ML-INTERVIEW.md).
- Wipro AI/ML Engineer interview set (reported, not official): 24 questions across technical Python & AI/ML, GenAI/RAG and coding, and client/managerial rounds, with detailed answers, client-delivery examples and diagrams: [WIPRO-AI-ML-INTERVIEW.md](WIPRO-AI-ML-INTERVIEW.md).
- Codebasics LangGraph interview set: 8 questions mapped to answers, with 3 new detailed answers (deterministic order totals, LangSmith latency debugging, customer-support agent design) and 3 expanded answers: [CODEBASICS-LANGGRAPH-INTERVIEW.md](CODEBASICS-LANGGRAPH-INTERVIEW.md).
