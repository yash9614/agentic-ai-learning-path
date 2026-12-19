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
- Every chunk should carry source, page, and optional section
- Final answer should cite sources

### 3. Evaluation in the loop
```mermaid
flowchart LR
    Build[Build RAG] --> Eval[RAGAS / custom eval]
    Eval --> Improve[Fix chunking / retrieval / prompt]
    Improve --> Eval
```
- Track Faithfulness and Context Precision first
- Keep a small golden set (20-50 examples)

### 4. Agent safety
- Least-privilege tools
- Timeouts and max iterations
- Human approval for write/destructive actions

### 5. Cost and latency
- Cache embeddings
- Stream tokens to the UI
- Smaller model for routing, larger for final answer

---

## Architecture — Production RAG Agent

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

## Must-Do Projects

| # | Project | Why |
|---|---------|-----|
| 1 | Simple RAG over your own docs | Loaders to generate |
| 2 | Hybrid + rerank upgrade | Industry baseline |
| 3 | RAG with RAGAS eval | Measure, don't just demo |
| 4 | Tool-using agent | create_agent / tool loop |
| 5 | Support-ticket triage (repo Project 1) | Portfolio piece |

---

## Interview Questions

156. How would you improve a RAG system that returns irrelevant chunks?
157. What metadata do you store with each chunk and why?
158. How do you evaluate a RAG pipeline before shipping?
159. When do you use a chain vs an agent?
160. How do you control cost and latency in a production RAG agent?
161. What guardrails do you put around tool-calling agents?
162. How would you add citations to a LangChain RAG answer?

Related: LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md
