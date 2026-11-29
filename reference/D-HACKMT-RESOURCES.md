# d-hackmt — High-Value Resources

Source: [github.com/d-hackmt](https://github.com/d-hackmt)

## Priority 1: Query Transformations

**Repo:** [d-hackmt/query-transformations](https://github.com/d-hackmt/query-transformations)

Nine techniques that improve retrieval before the vector search:

| # | Technique | Purpose |
|---|-----------|---------|
| 00 | Problems with naive RAG | Why raw similarity fails on ambiguous or conversational queries |
| 01 | Query rewriting | Turn vague queries into specific search queries |
| 02 | Step-back prompting | Generate broader conceptual questions for background context |
| 03 | Sub-query decomposition | Split complex questions into smaller ones |
| 04 | Multi-query generation + RRF | Multiple queries, fuse with Reciprocal Rank Fusion |
| 05 | Query routing | Route to the right data source or index |
| 06 | Query compression | Condense verbose chat queries to dense keywords |
| 07 | Contextual query enhancement | Use user role and history |
| 08 | Query translation to filters | Extract semantic query + metadata filters |
| 09 | Agentic RAG | ReAct-style query transformation agent with LangGraph |

Docs for each technique live in the `docs/` folder. Interactive demo linked from the README.

## Priority 2: Progressive LangGraph Path

**Repo:** [d-hackmt/langgraph-life](https://github.com/d-hackmt/langgraph-life)

Sequential learning path with notebooks and diagrams:

| Folder | Focus |
|--------|-------|
| 01-langgraph-basics | StateGraph, nodes, edges, conditional edges, reducers, first chatbot |
| 02-langgraph-components | Streaming, state schemas, tools, ReAct, memory |
| 03-debugging | langgraph.json, langgraph dev, Studio |
| 04-workflows | Prompt chaining, parallelization, routing, orchestrator-worker, evaluator-optimizer |
| 05-human-in-the-loop | Breakpoints, interrupt(), Command(resume=...) |
| 06-rag | Agentic, Corrective, Adaptive RAG |
| 07-multimodal | Page-image RAG with Gemini embeddings |

Also includes an interactive deck and hand-drawn diagrams.

## Priority 3: Enterprise Agentic RAG

**Repo:** [d-hackmt/8hr-MARATHON](https://github.com/d-hackmt/8hr-MARATHON)

Production-style agentic RAG with:

- LangGraph cyclic graph (planner decides conversational vs technical)
- NeMo Guardrails (blocks off-topic / jailbreak / injection before retrieval)
- Portkey LLM gateway (fallback between keys)
- Qdrant + FlashRank local cross-encoder reranking (bi-encoder top-15 → cross-encoder rerank)
- RAGAS evaluation suite + Streamlit demo
- Observability (LangSmith + Logfire)

Key pattern: two-stage retrieval (fast bi-encoder then local cross-encoder) + guardrails gate before any retrieval.

## Other Notable Repos

- `Nemo-Guardrails` / `guardrails-webinar` — input/output safety patterns
- `Agentic-Memory` — memory patterns
- `enterprise-rag-with-guardrails-gateways-evals-main` — enterprise RAG stack
- HR RAG / deployment repos — practical RAG examples

## How to Use with the Learning Path

| Learning Path Stage | d-hackmt Material |
|---------------------|-------------------|
| 02 LangGraph | langgraph-life 01–02 |
| 04 Agentic RAG | query-transformations (all 9) + langgraph-life 06-rag + 8hr-MARATHON |
| 05 HITL | langgraph-life 05-human-in-the-loop |
| 06 Workflows | langgraph-life 04-workflows |
| Production patterns | 8hr-MARATHON (guardrails, gateway, FlashRank, RAGAS) |

## Recommended Practice

1. Run the query-transformations notebook (especially multi-query + RRF and step-back).
2. Follow langgraph-life 01–06 in order.
3. Study the 8hr-MARATHON planner + guardrails + two-stage retrieval flow.

Cross-reference: [PRODUCTION-RAG-PIPELINE.md](PRODUCTION-RAG-PIPELINE.md), [RAGAS-METRICS.md](RAGAS-METRICS.md), [ULTIMATE-RAG-BOOTCAMP-DUMP.md](ULTIMATE-RAG-BOOTCAMP-DUMP.md).
