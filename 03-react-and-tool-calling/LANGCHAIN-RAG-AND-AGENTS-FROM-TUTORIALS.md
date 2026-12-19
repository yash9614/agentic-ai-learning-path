# LangChain — RAG Pipeline & Agents (from genai-langchain-tutorials)

> Best-of extract from the sourangshupal genai-langchain-tutorials series.  
> Covers loaders → splitters → embeddings → stores → retrieval upgrades → agents → RAGAS.

---

## End-to-End RAG Flow

```mermaid
flowchart LR
    Docs[Documents] --> Load[Loaders]
    Load --> Split[Text Splitters]
    Split --> Emb[Embeddings]
    Emb --> Store[Vector Store]
    Q[Query] --> QTrans[Optional Query Transform]
    QTrans --> Ret[Retrieve]
    Store --> Ret
    Ret --> Rerank[Optional Rerank]
    Rerank --> Gen[Generate]
    Gen --> Eval[RAGAS Eval]
```

---

## 1. Fundamentals & Simple RAG
- LCEL-style composition
- Basic retrieve → prompt → LLM chain
- Local option with Ollama (`local_rag_ollama.ipynb`)

## 2. Document Loaders
- PDF, web, CSV, JSON, HTML
- Keep metadata (source, page) for citations and filters

## 3. Text Splitting
- Chunk size + overlap trade-off
- Separators (paragraph → sentence → word)
- Recursive character splitter is the common default

## 4. Embeddings & Vector Stores
- Embedding model choice affects retrieval quality
- FAISS (local) and Chroma covered
- Persist indexes for reuse

## 5. Retrieval Upgrades
| Technique | Notebook | Benefit |
|-----------|----------|---------|
| Fusion retrieval | `02_fusion_retrieval` | Dense + sparse recall |
| Reranking | `03_reranking` | Better precision |
| Query transforms | `04_query_transformations` | HyDE, multi-query, etc. |
| External indexes | `08_External_Index_Retrievers` | Beyond local vector DBs |

## 6. Agents with LangChain
From `06_AI_Agents_with_LangChain.ipynb`:
- ReAct style reasoning
- Modern `create_agent`
- Path toward Deep Agents (planning, subagents)

```mermaid
flowchart TD
    User --> Agent[create_agent]
    Agent --> Tools[Tools]
    Tools --> Agent
    Agent --> Answer
```

## 7. Evaluation with RAGAS
- `RAGAS_Metrics_Deep_Dive.ipynb`
- `RAG_Evaluation_with_Ragas.ipynb`
- Metrics: Faithfulness, Answer Relevancy, Context Precision, Context Recall, Answer Correctness

---

## Industry Practices

1. Always store source metadata for citations.
2. Tune chunk size on a small eval set before scaling.
3. Prefer hybrid (fusion) + rerank for production retrieval.
4. Use query transforms for vague or multi-hop questions.
5. Evaluate with RAGAS (or equivalent) — don’t rely on “looks good”.
6. Keep tool sets least-privilege when moving from chains to agents.
7. Support a local model path (Ollama) for dev/offline.

---

## Mapping to This Repo

| Tutorial topic | Local guide |
|----------------|-------------|
| Loaders, splitters, embeddings | Stage 04 RAG fundamentals |
| Fusion, rerank, query transforms | Stage 04 production & advanced RAG |
| RAGAS | [RAGAS-FROM-DIVESH-SSE.md](../04-agentic-rag/RAGAS-FROM-DIVESH-SSE.md) + reference RAGAS metrics |
| Agents / create_agent | Stage 03 LangChain agent guides |
| Project use | Project 1 triage agent retrieval layer |

---

## Interview Prompts
- Walk through a LangChain RAG pipeline from document to answer.
- Why chunk overlap?
- When would you add a reranker?
- Difference between a chain and an agent in LangChain?
- Which RAGAS metrics measure retrieval vs generation?

**Source:** sourangshupal/genai-langchain-tutorials  
**Status:** LangChain section update from the uploaded tutorial series.
