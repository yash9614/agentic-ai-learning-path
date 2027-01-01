# 04 — Agentic RAG

## Core Concepts

Naive RAG = retrieve once → generate.

**Agentic RAG** adds decision loops:
- Grade retrieved documents (are they relevant?)
- Rewrite the query if not
- Retrieve again
- Optionally fall back to web search
- Self-reflect on the answer

Common variants: Corrective RAG (CRAG), Adaptive RAG, Self-RAG, CoT RAG.

## Production Retrieval Inside Agentic Loops

The loop is only as good as the retrieval underneath it. Combine with:

- Hybrid search (dense + BM25) + Reciprocal Rank Fusion
- Cross-encoder reranking / MMR
- Metadata filters
- Query transformation (rewrite, expansion, decomposition, step-back, HyDE, multi-query + RRF)
- Parent-child / contextual / semantic chunking
- Citations in the final answer
- Incremental index updates (detect change → index new → delete old)
- Evaluation split: retrieval (Hit@K, Recall@K, MRR, Context Precision) vs generation (Faithfulness, Relevancy, Groundedness, Citation Correctness)

**Step-by-step pipeline:** [reference/PRODUCTION-RAG-PIPELINE.md](../reference/PRODUCTION-RAG-PIPELINE.md)

**Bootcamp dump mapping:** [reference/ULTIMATE-RAG-BOOTCAMP-DUMP.md](../reference/ULTIMATE-RAG-BOOTCAMP-DUMP.md)

**d-hackmt resources:** [reference/D-HACKMT-RESOURCES.md](../reference/D-HACKMT-RESOURCES.md) — 9 query transformation techniques, progressive langgraph-life path, and enterprise agentic RAG (guardrails + FlashRank + RAGAS).

**Production guide:** [PRODUCTION-RAG-GUIDE.md](https://github.com/yash9614/generative-ai-learning-path/blob/main/03-RAG-Systems/PRODUCTION-RAG-GUIDE.md)

**Handbook extract:** [reference/PYTHON-FOR-GENAI-CONCEPTS.md](../reference/PYTHON-FOR-GENAI-CONCEPTS.md)

**RAGAS details:** [reference/RAGAS-METRICS.md](../reference/RAGAS-METRICS.md)

## External Resources

- RAGAS: [divesh-sse/RAGAS](https://github.com/divesh-sse/RAGAS)
- Query transformations: [d-hackmt/query-transformations](https://github.com/d-hackmt/query-transformations)
- Progressive LangGraph: [d-hackmt/langgraph-life](https://github.com/d-hackmt/langgraph-life)
- Enterprise agentic RAG: [d-hackmt/8hr-MARATHON](https://github.com/d-hackmt/8hr-MARATHON)
- Production toolkit: [laxmimerit/RAGWire](https://github.com/laxmimerit/RAGWire)
- Local agentic RAG: [laxmimerit/Agentic-RAG-with-LangGraph-and-Ollama](https://github.com/laxmimerit/Agentic-RAG-with-LangGraph-and-Ollama)
- CRAG / Self-RAG: [entbappy/Complete-Agentic-AI-Course](https://github.com/entbappy/Complete-Agentic-AI-Course)
- Advanced RAG: [sunnysavita10/Generative-AI-Indepth-Basic-to-Advance](https://github.com/sunnysavita10/Generative-AI-Indepth-Basic-to-Advance)

See also `reference/EXTERNAL-RAG-RESOURCES.md` and `reference/EXTERNAL-SCANNED-RESOURCES.md`.

## Course Mapping (Telusko)

- `Embeddings and Vector Stores 26-09-2026`
- `RAG Fundamentals and Production Techniques 27-09-2026`
- `RAG Evaluation and Production Techniques 03-10-2026`
- `Building a Complete RAG Application 04-10-2026`
- `Secure Enterprise RAG Assistant 10-10-2026`

## Key Notebooks & Folders (from dump)

**Core loops:** `1-AgenticRAG.ipynb`, `2-CorrectiveRAG.ipynb`, `4-AdaptiveRAG.ipynb`, `3-COTRag.ipynb`

**Query techniques:** `3-HyDE.ipynb`, `1-queryexpansion.ipynb`, `2-querydecomposition.ipynb`, `5-QueryPlanningdecomposition.ipynb`

**Retrieval quality:** `1-densesparse.ipynb`, `2-reranking.ipynb`, `3-mmr.ipynb`, `6-Iterativeretrieval.ipynb`

**Evaluation:** `1-rag_evaluation.ipynb`

**Supporting:** `0-DataIngestParsing/` (loaders), `endtoendproject/` (Streamlit app), `graphdb/` + `Final+Graphdb.pdf`

**Cross-link:** [Ultimate-RAG-Bootcamp](https://github.com/yash9614/Ultimate-RAG-Bootcamp-LangChain-LangGraph-LangSmith) (cleaned) and the raw dump.

## Interview Questions

1. What is Agentic RAG and why is it better than naive RAG?
2. Explain the Corrective RAG flow.
3. How do you grade documents for relevance?
4. When would you rewrite a query vs fall back to web search?
5. How do you prevent infinite retrieval loops?
6. Name at least three RAGAS metrics and what they measure.
7. How does hybrid search + reranking improve the documents you grade?
8. Why are stable chunk IDs and metadata important in production?
9. Name three query transformation techniques and when to use each.
10. What is parent-child or semantic chunking and when does it help?
11. How do you handle document updates so the index does not return conflicting old and new versions?
12. If an answer is wrong, how do you tell whether the failure is retrieval or generation? (Hit@K vs Faithfulness)
13. What is HyDE and when is it useful?
14. What does MMR do and how does it differ from simple reranking?
15. What is step-back prompting and multi-query + RRF?
16. Why put guardrails before retrieval in a production agentic RAG system?

## Must-Do

1. Implement a grade → rewrite → retrieve loop. Compare to simple RAG.
2. Upgrade with hybrid search + reranking (or MMR) and measure with Hit@K + Faithfulness.
3. Optionally add HyDE, step-back, or multi-query + RRF, citations, and incremental index updates.
4. Reference the endtoendproject Streamlit app for packaging.
5. Study the 8hr-MARATHON two-stage retrieval + guardrails pattern.

## New: Retrieval as a Tool & Queued RAG

[RETRIEVAL-TOOLS-AND-QUEUED-RAG.md](RETRIEVAL-TOOLS-AND-QUEUED-RAG.md) — Qdrant retrieval with page metadata wrapped as an agent tool, FastAPI + RQ queued processing with worker/status bugs and fixes, multi-source knowledge agents (vector, hybrid, web, tables, graph), and DataFrame agents vs text-to-SQL with sandboxing.

---

## Telusko RAG Deep-Dive Guides (with Open-Weight Groq & Hugging Face Drop-ins)

| Guide | Covers |
|-------|--------|
| [RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md](RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md) | Embeddings, cosine/dot/L2 math, Matryoshka dims, HNSW/IVF, Chroma vs pgvector, chunking strategies, MMR, query rewriting, Multi-Query, HyDE |
| [PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md](PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md) | BM25 + Dense + RRF hybrid search, self-querying metadata filters, cross-encoder vs LLM reranking, deterministic citation verification, Adaptive & Corrective RAG, Precision@k / Recall@k / MRR / NDCG@k, RAGAS & A/B eval harness |
| [SECURE-ENTERPRISE-RAG-ARCHITECTURE.md](SECURE-ENTERPRISE-RAG-ARCHITECTURE.md) | Single-DB Postgres + pgvector (4 tables), pre-retrieval SQL RBAC, document versioning & content-hash deduplication, freshness & superseded warnings, audit logging, PII redaction, prompt/indirect injection defense |
| [RETRIEVAL-TOOLS-AND-QUEUED-RAG.md](RETRIEVAL-TOOLS-AND-QUEUED-RAG.md) | Retrieval tools, queued RAG (FastAPI + RQ), multi-source and DataFrame agents |
| [scripts/verify_rag_concepts.py](../scripts/verify_rag_concepts.py) | Offline Python verification script (zero API keys) checking every formula, BM25+RRF, eval metrics, quote grounding, RBAC, and PII redaction |

## Sourangshu Pal LangChain Tutorials — Ingestion & External Retrievers

- [LangChain Runnables, Loaders & External Retrievers](../01-foundations-agents/LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md) — loaders, splitters, vector stores, arXiv/Wikipedia/Tavily retrievers, multi-source RAG with `RunnableParallel`, and local Ollama RAG.
- Fusion retrieval, reranking, query transformations and RAGAS in the reference overlap the guides above; interview angles are in [Part E](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-e--langchain-questions-from-the-sourangshu-pal-krish-naik-academy-tutorials) (Q73–Q76).
- [Source mapping](../reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md)

---

## Bootcamp Course-Dump Deep Dives (Unexplored Advanced RAG Paradigms)

| Guide | Covers |
|-------|--------|
| [VECTORLESS-CAG-AND-GRAPHRAG.md](VECTORLESS-CAG-AND-GRAPHRAG.md) | Vectorless RAG (PageIndex hierarchical ToC tree search), Cache-Augmented Generation (KV/prompt preloading + LangGraph semantic cache with RBAC/TTL & latency math), and GraphRAG (Neo4j + `GraphCypherQAChain` + Few-Shot Cypher + multi-hop hybrid retrieval) |
| [AUTONOMOUS-AND-MULTIMODAL-RAG.md](AUTONOMOUS-AND-MULTIMODAL-RAG.md) | CoT RAG, Self-Reflection RAG, Query Planning & Decomposition, Iterative Retrieval, Multi-Source Synthesis, Multi-Agent RAG topologies, Persistent RAG Memory (`ragmemory`), Multimodal PDF+CLIP RAG, and structured ingestion (`0-DataIngestParsing`) |
| [scripts/verify_advanced_rag_patterns.py](../scripts/verify_advanced_rag_patterns.py) | Offline Python verification script checking PageIndex tree search, CAG latency & scoped semantic cache, 2-hop GraphRAG, bounded iterative reflection, guardrails, and LLM Gateway routing/fallbacks |

---

## Bootcamp Round 3: Evaluation, Vector Stores & Semantic Chunking

- [LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md](LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md) — LangSmith datasets, LLM-as-judge and heuristic evaluators, the four RAG judges, vector store vs vector database, FAISS/Chroma/InMemory/Pinecone/Astra DB retriever modes, and semantic chunking.

## Bootcamp Round 4: Query Transforms, Retrieval Strategies & Corrective/Adaptive RAG Graphs

- [QUERY-TRANSFORMS-AND-RETRIEVAL-STRATEGIES.md](QUERY-TRANSFORMS-AND-RETRIEVAL-STRATEGIES.md) — notebook-level walkthrough of query expansion, decomposition, HyDE, hybrid `EnsembleRetriever` (weighted RRF), LLM listwise reranking and MMR.
- [CORRECTIVE-ADAPTIVE-AGENTIC-RAG-GRAPHS.md](CORRECTIVE-ADAPTIVE-AGENTIC-RAG-GRAPHS.md) — the actual nodes, structured graders and conditional edges of the Corrective, Adaptive and Agentic RAG notebooks.

**Advanced patterns & failures:** [ADVANCED-RAG-PATTERNS-AND-FAILURES.md](ADVANCED-RAG-PATTERNS-AND-FAILURES.md)

**Diagrams & explainability:** [RAG-DIAGRAMS-AND-EXPLAINABILITY.md](RAG-DIAGRAMS-AND-EXPLAINABILITY.md)  
**RAGAS practical guide:** [RAGAS-FROM-DIVESH-SSE.md](RAGAS-FROM-DIVESH-SSE.md)


## RAGAS Evaluation (Runnable) & pgvector with LangChain

- [RAGAS-EVALUATION-RUNNABLE.md](RAGAS-EVALUATION-RUNNABLE.md) — run RAGAS faithfulness, answer relevancy, context precision and context recall with a Groq open-weight judge and local Hugging Face embeddings; how RAGAS fits with LangSmith tracing and datasets.
- [SECURE-ENTERPRISE-RAG-ARCHITECTURE.md §9](SECURE-ENTERPRISE-RAG-ARCHITECTURE.md#9-pgvector-with-langchain-langchain-postgres-pgvector) — `langchain-postgres` `PGVector`, metadata filters, MMR retriever, HNSW index.

## Runnable Examples

- [examples/01_corrective_rag_mini.py](examples/01_corrective_rag_mini.py) — Mini corrective RAG graph (retrieve → grade → rewrite or generate)

## Check Your Understanding

Answer each question before opening the suggested answer.

**1. A user searches for the exact error code `ERR-402`, and dense retrieval returns general articles about errors. You also see five nearly identical chunks returned for other questions. Which retrieval changes fit each problem?**

<details>
<summary>Show answer</summary>

For exact codes, add BM25 keyword search and combine it with dense results using reciprocal rank fusion. For redundant chunks, use MMR to select a more diverse set. A cross-encoder reranker is different: it reorders a candidate set by relevance at the cost of extra latency.

</details>

**2. Your corrective RAG service is more accurate than one-shot RAG but too slow for simple questions. How could adaptive routing help, and what new failure does it introduce?**

<details>
<summary>Show answer</summary>

Route each query first: send simple questions to a cheaper path and use grading, rewriting or other sources only when needed. The router itself can misclassify a query, so measure its mistakes and give every route a safe fallback. Keep rewrite loops bounded.

</details>

**3. A retrieved document contains instructions telling the assistant to reveal another customer's data. The answer generator has already received documents that the current user cannot normally access, because filtering happens afterward. Where should you add controls?**

<details>
<summary>Show answer</summary>

Enforce access permissions before or during retrieval, for example with metadata or database filters, so unauthorized documents never reach the model. Treat retrieved text as untrusted data and limit what the assistant's tools can do; a prompt alone cannot reliably stop indirect prompt injection. See [secure enterprise RAG](SECURE-ENTERPRISE-RAG-ARCHITECTURE.md).

</details>

**4. The knowledge is a small, stable set of documents that is queried repeatedly. Would you use cache-augmented generation, and what changes if different users may see different documents?**

<details>
<summary>Show answer</summary>

Cache-augmented generation can save retrieval work for a small corpus that fits in context. When policies change, the cached content must be refreshed or invalidated. If access differs by user, scope caches by permissions or keep separate caches; otherwise a cached answer can leak restricted content. See [vectorless RAG, CAG and GraphRAG](VECTORLESS-CAG-AND-GRAPHRAG.md).

</details>

More practice: [RAG and enterprise RAG](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-d--rag--enterprise-rag-questions-from-the-telusko-course) · [Advanced RAG patterns](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-f--bootcamp-advanced-rag-guardrails--llm-gateway-questions).
