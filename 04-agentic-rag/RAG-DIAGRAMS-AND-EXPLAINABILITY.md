# RAG Diagrams & Explainability

> Visual explanations for the RAG section.  
> Use alongside the production and advanced pattern guides.

---

## 1. Basic RAG Flow

```mermaid
flowchart LR
    Q[User Query] --> E[Embed Query]
    E --> R[Retrieve Top-K]
    R --> C[Context Chunks]
    C --> G[Generate Answer]
    G --> A[Answer + Citations]
```

## 2. Corrective RAG

```mermaid
flowchart TD
    Q[Query] --> Ret[Retrieve]
    Ret --> Grade{Relevant?}
    Grade -->|Yes| Gen[Generate]
    Grade -->|No| Rewrite[Rewrite Query]
    Rewrite --> Ret
    Gen --> Ans[Answer]
```

## 3. Hybrid Retrieval + RRF

```mermaid
flowchart TD
    Q[Query] --> Dense[Dense Vector Search]
    Q --> BM25[BM25 Keyword Search]
    Dense --> RRF[Reciprocal Rank Fusion]
    BM25 --> RRF
    RRF --> Rerank[Optional Reranker]
    Rerank --> TopK[Final Top-K]
```

## 4. Pre-retrieval RBAC (Enterprise)

```mermaid
flowchart TD
    Q[Query + User Context] --> Filter[SQL Filter on visibility/team]
    Filter --> Candidates[Only Allowed Chunks]
    Candidates --> Rank[Vector + BM25 Ranking]
    Rank --> Gen[Generate]
```

## 5. Evaluation Split

```mermaid
flowchart LR
    subgraph Retrieval
        H[Hit@K]
        R[Recall@K]
        CP[Context Precision]
        CR[Context Recall]
    end
    subgraph Generation
        F[Faithfulness]
        AR[Answer Relevancy]
        AC[Answer Correctness]
    end
    Retrieval --> Generation
```

## 6. Agentic RAG Decision Loop

```mermaid
flowchart TD
    Start[Query] --> Decide{Need retrieval?}
    Decide -->|No| Direct[Answer from model]
    Decide -->|Yes| Ret[Retrieve]
    Ret --> Grade{Good context?}
    Grade -->|No| Rewrite[Rewrite / decompose]
    Rewrite --> Ret
    Grade -->|Yes| Gen[Generate]
    Gen --> Reflect{Grounded?}
    Reflect -->|No| Ret
    Reflect -->|Yes| End[Final Answer]
```

## 7. Failure Mode Quick Map

| Symptom | Likely layer | First check |
|---------|--------------|-------------|
| Wrong document retrieved | Retrieval | Hybrid + metadata filter |
| Right doc, wrong rank | Retrieval | Reranker |
| Answer invents facts | Generation | Faithfulness / groundedness judge |
| Misses part of question | Retrieval or Generation | Context Recall + decomposition |
| Vague query fails | Query | HyDE or multi-query |

---

## Related
- [ADVANCED-RAG-PATTERNS-AND-FAILURES.md](ADVANCED-RAG-PATTERNS-AND-FAILURES.md)
- [PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md](PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md)
- [RAGAS-FROM-DIVESH-SSE.md](RAGAS-FROM-DIVESH-SSE.md)
