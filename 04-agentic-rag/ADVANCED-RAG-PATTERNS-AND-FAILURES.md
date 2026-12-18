# Advanced RAG Patterns & Failure Modes

> Additional material for the RAG section.  
> Sources: Telusko notes, sourangshupal (advanced-rag-tutorials, 14-rag-failures), Ultimate RAG Bootcamp.

---

## 1. Query Transformation Techniques
**Sources:** Ultimate Bootcamp `05-query-transforms`, sourangshupal `01_HyDe`, `04_query_transformations`

| Technique | Idea | When it helps |
|-----------|------|---------------|
| **HyDE** | Generate a hypothetical answer, embed that, then retrieve | Vague or poorly worded queries |
| **Multi-query / expansion** | Generate several query variants and fuse results | Low recall |
| **Decomposition** | Break complex question into sub-questions | Multi-hop support tickets |
| **Step-back** | Ask a higher-level question first | Abstract or principle-based queries |
| **Query planning** | Explicit plan of what to retrieve | Multi-step agentic RAG |

## 2. Advanced Retrieval
**Sources:** sourangshupal advanced-rag-tutorials

- **Fusion retrieval** — combine dense + sparse (BM25) rankings
- **Reranking** — cross-encoder or similar on top-k
- **Context enrichment / window** — pull neighboring chunks after hit
- **Adaptive retrieval** — choose strategy based on query type
- **Sparse / multi-vector embeddings** (e.g. BGE-M3) — better lexical + semantic mix

## 3. RAG Pattern Variants
**Source:** Ultimate Bootcamp `06-rag-patterns`

| Pattern | Core loop |
|---------|-----------|
| **Corrective RAG** | Retrieve → grade → rewrite if poor → re-retrieve |
| **Adaptive RAG** | Route to different retrieval strategies |
| **Self-reflective / Self-RAG** | Model decides when to retrieve and critiques its own answer |
| **Iterative retrieval** | Multiple retrieve-generate cycles |
| **Chain-of-thought RAG** | Reason step-by-step over retrieved context |
| **Cache-augmented (CAG)** | Cache frequent results |
| **Multimodal RAG** | Retrieve from page images or mixed modalities |

## 4. Common RAG Failure Modes
**Source:** sourangshupal/14-rag-failures

| Failure | What goes wrong | Mitigation |
|---------|-----------------|------------|
| Multi-hop | Answer needs facts from multiple chunks | Decomposition + iterative retrieval |
| Casual synthesis | Model blends unrelated chunks | Stronger grading + citations |
| Entity ambiguity | Wrong entity retrieved | Metadata filters + query rewrite |
| Implicit hallucination | Answer adds unsupported details | Groundedness check / judge |
| Aggregation | Needs to combine many pieces | Map-reduce style or explicit aggregation step |
| Scattered evidence | Relevant bits spread out | Larger window or parent-child chunks |
| Hierarchy | Misses parent/child structure | Hierarchical or parent-document retrieval |
| Directionality | Confuses cause/effect or order | Better chunking + explicit reasoning |
| Intersection | Needs overlap of conditions | Structured filters + multi-query |

## 5. Tie-in to Project 1 (Support Triage)

- Use **Corrective RAG** when first retrieval misses the policy.
- Use **metadata filters** (team, severity, product) for pre-retrieval control.
- Add a **groundedness check** before returning a suggestion.
- Report **Hit@K** or classification accuracy in the eval script.
- Optional: HyDE or multi-query for vague ticket descriptions.

## 6. Telusko Notes Reinforcement

From the detailed session notes:
- Hybrid BM25 + dense + RRF
- Pre-retrieval RBAC on Postgres/pgvector
- Evaluation trio: relevance, groundedness, citation accuracy
- Chunk size/overlap experiments matter

---

## Related Local Guides
- [PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md](PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md)
- [CORRECTIVE-ADAPTIVE-AGENTIC-RAG-GRAPHS.md](CORRECTIVE-ADAPTIVE-AGENTIC-RAG-GRAPHS.md)
- [QUERY-TRANSFORMS-AND-RETRIEVAL-STRATEGIES.md](QUERY-TRANSFORMS-AND-RETRIEVAL-STRATEGIES.md)
- [SECURE-ENTERPRISE-RAG-ARCHITECTURE.md](SECURE-ENTERPRISE-RAG-ARCHITECTURE.md)

## External Links
- https://github.com/sourangshupal/advanced-rag-tutorials
- https://github.com/sourangshupal/14-rag-failures
- https://github.com/yash9614/Ultimate-RAG-Bootcamp-LangChain-LangGraph-LangSmith
