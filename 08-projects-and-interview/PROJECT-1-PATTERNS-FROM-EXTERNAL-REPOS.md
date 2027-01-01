# Patterns for Project 1 (Support-Ticket Triage) — From External Repos

> Focused extract only. Supports the two priority projects.  
> Does not expand the general guide collection.

---

## 1. Agentic / Corrective RAG loop
**Source:** d-hackmt/langgraph-life/06-rag (`1-AgenticRAG.ipynb`, `2-CorrectiveRAG.ipynb`)

Pattern to reuse:
- Retrieve
- Grade relevance
- If poor → rewrite query and re-retrieve
- Generate answer with citations

Use this for the triage agent when the first retrieval does not contain a clear policy match.

## 2. Durable checkpoint + HITL
**Sources:**  
- sourangshupal/langraph-tutorials `05_human_in_the_loop_streaming.ipynb`  
- Nrish `full-stack-ai-with-python/langraph_learn/chat_checkpoint.py` (MongoDB example)

For Project 2 (HITL variant):
- Compile with a checkpointer (SQLite or Postgres)
- `interrupt()` on low-confidence or high-severity tickets
- Resume with `Command(resume=...)`
- Same `thread_id` must survive restart

## 3. FastAPI + retrieval service shape
**Source:** Nrish `full-stack-ai-with-python/rag/` and `rag_queue/`

Useful structure:
- Separate retrieval function / service
- FastAPI endpoint that calls the graph
- Optional queue for heavier ingest (not required for v1)

## 4. Text cleaning before embed
**Source:** laxmimerit/preprocess_kgptalkie

Run basic cleaning (contractions, extra whitespace, etc.) on ticket text before chunking and embedding. Improves retrieval quality on noisy support data.

## 5. Streaming for the API
**Source:** sourangshupal `05_...` and Telusko streaming modes

For `/triage/stream`:
- Use `stream_mode="messages"` (or `["updates", "messages"]`)
- Yield tokens to the client

---

## Minimal Implementation Order for Project 1

1. Ingest script → pgvector (with light preprocessing)
2. Simple retrieve → generate graph
3. Add grade → rewrite (Corrective RAG)
4. Wrap in FastAPI
5. Dockerize
6. Add small eval set + script
7. (Project 2) Add interrupt + durable checkpointer

---

## Links
- https://github.com/d-hackmt/langgraph-life/tree/main/06-rag
- https://github.com/sourangshupal/langraph-tutorials
- https://github.com/yash9614/Nrish_Karik_SataDience/tree/main/full-stack-ai-with-python
- https://github.com/laxmimerit/preprocess_kgptalkie

**Status:** Supporting material for the two priority projects only. These patterns are implemented in [projects/support-triage/](../projects/support-triage/README.md).
