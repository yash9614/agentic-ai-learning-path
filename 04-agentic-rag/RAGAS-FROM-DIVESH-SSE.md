# RAGAS — From divesh-sse/RAGAS

> Practical RAGAS reference based on  
> https://github.com/divesh-sse/RAGAS  
> Live demo: https://ragasz.streamlit.app/

---

## What the Repo Shows

A small product-catalog RAG system evaluated with RAGAS, plus a Streamlit app.

Two parts:
1. `evals.ipynb` — learn each metric in isolation with mock data
2. `app.py` — run a real RAG pipeline and evaluate it end-to-end

```mermaid
flowchart LR
    A[evals.ipynb\nLearn metrics] --> B[app.py\nReal pipeline + eval]
```

---

## Core RAGAS Metrics Covered

| Metric | Layer | Question it answers |
|--------|-------|---------------------|
| **Faithfulness** | Generation | Does the answer stick to the retrieved context? |
| **Answer Relevancy** | Generation | Does the answer address the question? |
| **Context Precision** | Retrieval | Are the right chunks ranked first? |
| **Context Recall** | Retrieval | Did retrieval fetch everything needed? |
| **Answer Correctness** | Generation | Does the answer match ground truth? |
| **Tool Correctness** | Agent | Did the agent call the right tool? |

---

## Why It Matters for This Repo

- Gives concrete experiments for each failure mode
- Shows how to go from “looks fine” to numeric scores
- Directly useful for the **eval script** required in Project 1 (support-ticket triage)

### Suggested use in Project 1
1. Create a small labeled set of tickets (question, expected category or key facts).
2. Run retrieval and generation.
3. Compute at least:
   - Context Precision / Hit@K (retrieval)
   - Faithfulness (generation)
4. Commit the numbers in the project README.

---

## Repo Structure (high level)

- `evals.ipynb` / `evals/` — metric experiments
- `rag/` — RAG pipeline pieces
- `app.py` + `ui/` — Streamlit demo
- `goldens.json` — example golden data
- `DOCS`, PDFs, notes — extra explanations

---

## Related Local Guides
- [RAG-DIAGRAMS-AND-EXPLAINABILITY.md](RAG-DIAGRAMS-AND-EXPLAINABILITY.md)
- [PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md](PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md)
- [reference/RAGAS-METRICS.md](../reference/RAGAS-METRICS.md)

**Source:** https://github.com/divesh-sse/RAGAS
