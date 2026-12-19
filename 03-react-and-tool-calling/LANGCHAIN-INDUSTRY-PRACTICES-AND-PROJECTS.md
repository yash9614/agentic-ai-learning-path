# LangChain — Industry Practices, Diagrams & Must-Do Projects

> Practical, interview-ready layer on top of the LangChain tutorials extract.

---

## Industry Practices

### 1. Retrieval quality before generation quality
```mermaid
flowchart TD
    A[Bad retrieval] --> B[Even a strong LLM fails]
    C[Good retrieval + rerank] --> D[Reliable answers]
```
- Hybrid (dense + BM25) + reranker is the common production baseline
- Measure Hit@K / Context Precision before tuning prompts

### 2. Citations and metadata
- Every chunk should carry `source`, `page`, and optional `section`
- Final answer should cite sources
- Enables audit and user trust

### 3. Evaluation in the loop
```mermaid
flowchart LR
    Build[Build RAG] --> Eval[RAGAS / custom eval]
    Eval --> Improve[Fix chunking / retrieval / prompt]
    Improve --> Eval
```
- Faithfulness and Context Precision are the first two metrics to track
- Keep a small golden set (20–50 examples)

### 4. Agent safety
- Least-privilege tools
- Timeouts and max iterations
- Human approval for write/destructive actions
- Log tool calls without secrets

### 5. Cost and latency
- Cache embeddings
- Cache stable retrieval nodes where appropriate
- Stream tokens to the UI
- Use smaller models for classification/routing, larger for final answer

---

## Architecture Diagram — Production LangChain RAG Agent

```mermaid
flowchart TD
    User --> API[FastAPI]
    API --> Agent[LangChain / LangGraph Agent]
    Agent --> Router{Need retrieval?}
    Router -->|Yes| Ret[Hybrid Retriever]
    Ret --> Rerank[Reranker]
    Rerank --> Gen[Generate + Cite]
    Router -->|No| Gen
    Gen --> API
    Agent --> Trace[LangSmith / Langfuse]
```

---

## Must-Do Projects (LangChain-focused)

| # | Project | Why | Ties to |
|---|---------|-----|---------|
| 1 | **Simple RAG over your own docs** | Proves loaders → split → embed → retrieve → generate | Tutorials 01–05 |
| 2 | **Hybrid + rerank upgrade** | Industry baseline retrieval | Fusion + reranking notebooks |
| 3 | **RAG with RAGAS eval** | Shows you measure, not just demo | RAGAS notebooks |
| 4 | **Tool-using agent** (`create_agent`) | ReAct / tool loop | Notebook 06 |
| 5 | **Support-ticket triage** (repo Project 1) | Combines RAG + agent + API + Docker + eval | Priority project |

Do 1–3 as learning reps; 5 is the one that matters for your portfolio.

---

## Interview Questions (Industry Angle)

156. How would you improve a RAG system that returns irrelevant chunks?
157. What metadata do you store with each chunk and why?
158. How do you evaluate a RAG pipeline before shipping?
159. When do you use a chain vs an agent?
160. How do you control cost and latency in a production RAG agent?
161. What guardrails do you put around tool-calling agents?
162. How would you add citations to a LangChain RAG answer?

---

## Diagram — Chain vs Agent

```mermaid
flowchart LR
    subgraph Chain
        C1[Fixed steps] --> C2[Predictable]
    end
    subgraph Agent
        A1[Decides tools] --> A2[Flexible but needs limits]
    end
```

---

## Related
- [LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md](LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md)
- [PROJECTS.md](../PROJECTS.md)
- Stage 04 RAG guides

**Status:** Industry practices + must-do projects for the LangChain section.
