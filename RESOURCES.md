# Resources and Further Reading

[Back to the learning path](README.md)

- [Start Here](#start-here)
- [Core Path (Telusko session order)](#core-path-telusko-session-order)
- [Provisional / Optional](#provisional--optional)
- [Interview Practice](#interview-practice)
- [Industry Guides: MCP Resources & Subscriptions, A2A Security, Production Approvals](#industry-guides-mcp-resources--subscriptions-a2a-security-production-approvals)
- [Industry Guides: LLM Observability & MCP/A2A Integration Debugging (Telusko Parts 33 & 34)](#industry-guides-llm-observability--mcpa2a-integration-debugging-telusko-parts-33--34)
- [Runnable Production Examples](#runnable-production-examples)
- [Review-Gap Guides: LangGraph Mechanics, OpenAI Agents SDK, RAGAS, pgvector & LCEL Migration](#review-gap-guides-langgraph-mechanics-openai-agents-sdk-ragas-pgvector--lcel-migration)
- [Next to Learn (Optional)](#next-to-learn-optional)
- [Course Code: MCP, A2A and LangSmith (Telusko Sessions 33–34)](#course-code-mcp-a2a-and-langsmith-telusko-sessions-3334)

## Start Here

1. [ROADMAP.md](ROADMAP.md) — short sequenced path (Telusko order)
2. [PROJECTS.md](PROJECTS.md) — two priority projects only
3. [reference/9-AGENTIC-AI-CONCEPTS.md](reference/9-AGENTIC-AI-CONCEPTS.md) — mental model (Harness, Memory & State, Skills, RAG, MCP, Evals, Orchestration, Multi-Agent, A2A)
4. [reference/5-LAYERS-AI-ENGINEERING.md](reference/5-LAYERS-AI-ENGINEERING.md) — Prompt → Context → Harness → Loop → Graph progression
5. [reference/23-AI-ENGINEERING-CONCEPTS.md](reference/23-AI-ENGINEERING-CONCEPTS.md) — 23-concept checklist (tokens through LLMOps)
6. Work the stages below in order

---

## Core Path (Telusko session order)

```mermaid
graph LR
    A[Foundations] --> B[LangGraph Basics → HITL]
    B --> C[Tools & ReAct]
    C --> D[Agentic RAG]
    D --> E[HITL + Durable Checkpoints]
    E --> F[Workflows & Multi-Agent]
    F --> G[MCP]
    G --> H[Two Priority Projects]
```

| Stage | Folder | Focus |
|-------|--------|-------|
| 1 | [01-foundations-agents](01-foundations-agents) | Agentic mindset, first LLM calls |
| 2 | [02-langgraph-basics](02-langgraph-basics) | State, nodes, edges, reducers, foundations → HITL |
| 3 | [03-react-and-tool-calling](03-react-and-tool-calling) | Tools, ReAct, create_agent |
| 4 | [04-agentic-rag](04-agentic-rag) | Corrective / adaptive RAG, hybrid search |
| 5 | [05-human-in-the-loop](05-human-in-the-loop) | Interrupts, checkpoints |
| 6 | [06-workflows-and-routing](06-workflows-and-routing) | Routing, subgraphs, CrewAI (optional) |
| 7 | [07-mcp-integration](07-mcp-integration) | MCP tools |
| 8 | [08-projects-and-interview](08-projects-and-interview) | Interview practice + project specs |

**Key guide:** [02-langgraph-basics/LANGGRAPH-FOUNDATIONS-TO-HITL.md](02-langgraph-basics/LANGGRAPH-FOUNDATIONS-TO-HITL.md)

---

## Provisional / Optional

- Optional deep dives live in `reference/` (GraphRAG, voice, and bootcamp materials).
- **Codebasics practical companions:** [reference/CODEBASICS-PRACTICAL-COMPANIONS.md](reference/CODEBASICS-PRACTICAL-COMPANIONS.md) — progressive LangGraph crash course notebooks, CrewAI crash course, MCP exercise, and project patterns (HR Assist, Travel Assistant) from [bode_casics_aigen](https://github.com/yash9614/bode_casics_aigen). Use for hands-on practice; prefer the industrial notes and priority projects in this path for production readiness. Adapted examples also live in the generative path.
- CrewAI has dedicated guides in [06-workflows-and-routing](06-workflows-and-routing/README.md): [CREWAI-CREWS-AND-FLOWS.md](06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md), [CREWAI-CORE-PATTERNS-WORKED.md](06-workflows-and-routing/CREWAI-CORE-PATTERNS-WORKED.md) and [CREWAI-ADVANCED-PATTERNS-EXPANDED.md](06-workflows-and-routing/CREWAI-ADVANCED-PATTERNS-EXPANDED.md).
- [examples/crewai-support-triage/](examples/crewai-support-triage/README.md) — CrewAI support-triage demo (`@CrewBase` + YAML, guardrail retries, Flow with `@persist` resume vs fork and `@human_feedback`, conversational `handle_turn()`, knowledge sources) and the same router in LangGraph; interview answers in [Part N](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-n--crewai-crews-flows--langgraph-comparison).
- [JPMorgan Applied AI/ML interview set](08-projects-and-interview/JPMORGAN-APPLIED-AI-ML-INTERVIEW.md) — 19 reported interview questions with detailed answers, financial-services examples and Mermaid diagrams; runnable snippets in [examples/jpmc-interview-snippets/](examples/jpmc-interview-snippets/README.md).
- [Wipro AI/ML interview set](08-projects-and-interview/WIPRO-AI-ML-INTERVIEW.md) — 24 reported interview questions with detailed answers, client-delivery examples and Mermaid diagrams; runnable coding answers in [examples/wipro-interview-snippets/](examples/wipro-interview-snippets/README.md).
- A2A is covered in [07-mcp-integration](07-mcp-integration/README.md): [A2A-AND-MCP-INTEROPERABILITY.md](07-mcp-integration/A2A-AND-MCP-INTEROPERABILITY.md) and [MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md](07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md).

---

## Interview Practice

- **[reference/9-AGENTIC-AI-CONCEPTS.md](reference/9-AGENTIC-AI-CONCEPTS.md)** — 9 core concepts (Harness, Memory & State, Skills, RAG, MCP, Evals, Orchestration, Multi-Agent, A2A)
- **[reference/5-LAYERS-AI-ENGINEERING.md](reference/5-LAYERS-AI-ENGINEERING.md)** — 5 layers (Prompt, Context, Harness, Loop, Graph Engineering)
- **[reference/23-AI-ENGINEERING-CONCEPTS.md](reference/23-AI-ENGINEERING-CONCEPTS.md)** — 23-concept checklist (tokens through LLMOps)
- **[reference/TELUSKO-MUST-KNOW-EXAMPLES.md](reference/TELUSKO-MUST-KNOW-EXAMPLES.md)** — Must-know code patterns from Telusko (MCP server, interrupt/HITL, reducers, Send, tool calling)
- **[reference/INDUSTRY-AGENTIC-PRACTICES.md](reference/INDUSTRY-AGENTIC-PRACTICES.md)** — Industry-focused practices and strong interview answers
- [INTERVIEW-QUESTIONS.md](INTERVIEW-QUESTIONS.md) — core question list
- [08-projects-and-interview/DEBUGGING-SCENARIOS.md](08-projects-and-interview/DEBUGGING-SCENARIOS.md) — answered questions and spot-the-bug scenarios
- [08-projects-and-interview/CODEBASICS-LANGGRAPH-INTERVIEW.md](08-projects-and-interview/CODEBASICS-LANGGRAPH-INTERVIEW.md) — 8 Codebasics LangGraph questions: 3 new answers, 3 expanded answers and 2 links to existing answers, with an [offline demo](examples/langgraph-support-interview/README.md)

Being able to explain *your* design matters more than reciting pre-written answers.

## Industry Guides: MCP Resources & Subscriptions, A2A Security, Production Approvals

- [07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md](07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md) — MCP prompts, resources and subscriptions; A2A agents across frameworks; A2A API-key authentication and per-skill scopes.
- [06-workflows-and-routing/PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md](06-workflows-and-routing/PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md) — LLM recommends, deterministic rules decide, humans approve: production approval design for agent actions with side effects.
- Interview prep: answered questions Q163–Q192 and Spot-the-Bug scenarios S98–S109 in [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part I](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-i--mcp-prompts-resources--subscriptions-a2a-agents-a2a-authentication--production-approvals).

## Industry Guides: LLM Observability & MCP/A2A Integration Debugging (Telusko Parts 33 & 34)

- [06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md](06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md) — why LLM apps need tracing, project/trace/run, enabling LangSmith with Groq / Hugging Face models, monitoring dashboards, P50 vs P99, alerts, playground and model migration, trace privacy, and open-source backends.
- [07-mcp-integration/MCP-A2A-INTEGRATION-DEBUGGING-AND-CLIENT-PITFALLS.md](07-mcp-integration/MCP-A2A-INTEGRATION-DEBUGGING-AND-CLIENT-PITFALLS.md) — project naming trap, MCP client discovery asymmetries, subscription debugging, A2A capabilities vs skills, executor contract, event stream handling, orchestrator grounding, auth edge cases, and reviewer-model choice.
- Interview prep: answered questions Q193–Q222 and Spot-the-Bug scenarios S110–S119 in [08-projects-and-interview/DEBUGGING-SCENARIOS.md — Part J](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-j--llm-observability-tracing--monitoring-and-mcp--a2a-integration-debugging).

## Runnable Production Examples

- [examples/production-patterns/](examples/production-patterns/README.md) — MCP notes server and client with subscriptions, A2A hotel agent with API-key auth and per-skill scopes plus client, deterministic refund rules with locked idempotent approvals, LangGraph `interrupt()` approval, LangSmith-traced RAG with custom evaluators, and a LiteLLM fallback chain. Code labs are linked from the MCP/A2A, approvals and observability guides; interview prep: [Part K](08-projects-and-interview/DEBUGGING-SCENARIOS.md).

## Review-Gap Guides: LangGraph Mechanics, OpenAI Agents SDK, RAGAS, pgvector & LCEL Migration

- [02-langgraph-basics/LANGGRAPH-MECHANICS-SEND-SUBGRAPHS-CHECKPOINTS-STREAMING.md](02-langgraph-basics/LANGGRAPH-MECHANICS-SEND-SUBGRAPHS-CHECKPOINTS-STREAMING.md) — parallel fan-out + reducers, `Send` map-reduce, subgraphs, `Command(goto=...)`, `interrupt()`/`Command(resume=...)`, SQLite and Postgres checkpointers, sync and async streaming.
- [06-workflows-and-routing/OPENAI-AGENTS-SDK.md](06-workflows-and-routing/OPENAI-AGENTS-SDK.md) — Agent, Runner, function tools, handoffs vs agents-as-tools, guardrails, sessions, tracing, and Groq / Hugging Face endpoints.
- [04-agentic-rag/RAGAS-EVALUATION-RUNNABLE.md](04-agentic-rag/RAGAS-EVALUATION-RUNNABLE.md) — running RAGAS faithfulness, answer relevancy, context precision and recall with an open-weight judge, and how it fits with LangSmith.
- [04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md](04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md#9-pgvector-with-langchain-langchain-postgres-pgvector) — pgvector with `langchain-postgres` `PGVector`, metadata filters and HNSW.
- [examples/review-gaps/](examples/review-gaps/README.md) — runnable examples for the guides above plus CrewAI.
- Interview prep: [Part L](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-l--review-gaps-langgraph-mechanics-crewai-openai-agents-sdk-ragas-pgvector--lcel-migration).

## Next to Learn (Optional)

- **Langfuse** — open-source, self-hostable tracing and evaluation; see the backend comparison in [LLM Observability](06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md#8-tool-choices) and [Langfuse docs](https://langfuse.com/docs).
- **DSPy** — programming and optimizing LM pipelines with signatures and optimizers instead of hand-written prompts: [dspy.ai](https://dspy.ai/).
- **AutoGen / AG2** — Microsoft's multi-agent conversation framework; compare with CrewAI and LangGraph using the framework matrix in [DIAGRAMS-AND-DECISION-MATRICES.md](08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md).
- **Amazon Bedrock AgentCore** — managed runtime, memory, gateway and observability for deploying agents on AWS: [AWS docs](https://docs.aws.amazon.com/bedrock-agentcore/).

## Course Code: MCP, A2A and LangSmith (Telusko Sessions 33–34)

This repo is the **single home** for MCP, A2A and LangSmith depth; other repos link here.

- [`examples/course-mcp-project/`](examples/course-mcp-project/README.md) — trimmed course `MCP_Project`: tools, prompts, resources, template and subscriptions on the low-level MCP server, over Streamable HTTP or stdio.
- [`examples/course-a2a-project/`](examples/course-a2a-project/README.md) — trimmed course `A2A_Project`: Weather (LangGraph), Hotel (CrewAI) and Travel agents over A2A, Groq by default, offline mode.
- [`examples/course-a2a-auth-project/`](examples/course-a2a-auth-project/README.md) — trimmed course `a2a_auth_project`: API-key authentication (401) and action-level scope authorization (`REJECTED`), locally generated keys.
- [`examples/langsmith-rag-eval/`](examples/langsmith-rag-eval/README.md) — LangSmith RAG demo with `@traceable`, a synthetic dataset, `client.evaluate` and offline P50/P99.
- Guides: [MCP prompts, resources, subscriptions and gaps](07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md#12-course-code-transports-and-the-mcp-features-the-session-did-not-cover) · [A2A and MCP interoperability](07-mcp-integration/A2A-AND-MCP-INTEROPERABILITY.md) · [LangSmith guide (canonical)](06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md#14-langsmith-in-practice-the-canonical-rag-demo-datasets-experiments-studio)
- Session map: [reference/TELUSKO-SESSION-MAP.md](reference/TELUSKO-SESSION-MAP.md#sessions-3334-course-code-guides-and-examples) · Interview: [Part M](08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-m--course-code-mcp-primitives-a2a-a2a-security--langsmith-sessions-3334)
