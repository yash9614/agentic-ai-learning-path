# Building Production RAG Systems — Concept Extract

Step-by-step progression from naive RAG to production-ready RAG. Based on the numbered scripts and DOCS.md in the source material.

## Naive RAG vs Production RAG

**Naive RAG:** Load → chunk → embed → vector search → top-k → LLM → answer.

Problems: poor retrieval on synonymy, irrelevant context noise, no filtering, no ranking quality control, no citations, no updates, no evaluation.

**Production RAG** adds layers on top of the basic pipeline.

## Pipeline Stages (Scripts 01–12)

| Script | Stage | Key Idea |
|--------|-------|----------|
| 01 | Document ingestion | Load and prepare source documents |
| 02 | Chunking | Split with overlap; consider parent-child / contextual headers |
| 03 | Embeddings | Convert text to vectors |
| 04 | Database index | Store in vector DB (e.g. Pinecone) with namespaces |
| 05 | Metadata filtering | Filter by source, topic, status, date before or with search |
| 06 | Hybrid search | Dense (vector) + sparse (BM25) + Reciprocal Rank Fusion (RRF) |
| 07 | Query transformation | Rewrite / expand / decompose query before retrieval |
| 08 | Reranking | Cross-encoder or LLM re-order top candidates |
| 09 | Multimodal RAG | Handle images / tables alongside text |
| 10 | Citation generation | Answer with source IDs; map back to real documents/pages |
| 11 | Index updates | Detect changes, index new chunks, delete old (avoid conflicting versions) |
| 12 | Evaluation | Separate retrieval metrics from generation metrics |

## Hybrid Search + RRF (Core Pattern)

```text
Query
  ├─ Dense (vector similarity)
  └─ Sparse (BM25 keyword)
         ↓
Reciprocal Rank Fusion
         ↓
Rerank top candidates
         ↓
LLM with citations
```

RRF score for a document: sum over lists of `1 / (constant + rank)` (constant often 60).

## Evaluation Split

**Retrieval (did we find the right info?):**
- Hit@K — at least one correct doc in top K
- Recall@K — fraction of relevant docs found in top K
- MRR — rank of first correct result
- Context Precision — fraction of retrieved chunks that are useful

**Generation (did the LLM use it correctly?):**
- Faithfulness — claims supported by context
- Answer / Response Relevancy — answers the question
- Groundedness — based on evidence, not model knowledge
- Citation Correctness — citations point to supporting sources

```text
Wrong answer?
  → Was correct context retrieved?
      No  → fix retrieval (hybrid, rewrite, rerank, filters, chunking)
      Yes → fix generation (prompt, model, citations)
```

## Incremental Indexing

Documents change. Process:
1. Detect change
2. Create new version / chunks
3. Index new chunks
4. Delete old chunks
5. Index now contains only current data

## How This Maps to the Learning Path

- Stage 04 (Agentic RAG) — use hybrid + rerank + evaluation inside the grade → rewrite → re-retrieve loop
- Interview questions — hybrid RRF, parent-child chunking, Hit@K vs Faithfulness, index updates
- Must-do projects — upgrade Agentic RAG project with hybrid search and RAGAS-style evaluation

## Related Files

- [RAGAS-METRICS.md](RAGAS-METRICS.md)
- [PYTHON-FOR-GENAI-CONCEPTS.md](PYTHON-FOR-GENAI-CONCEPTS.md)
- [EXTERNAL-RAG-RESOURCES.md](EXTERNAL-RAG-RESOURCES.md)
- Generative path: `03-RAG-Systems/PRODUCTION-RAG-GUIDE.md`
