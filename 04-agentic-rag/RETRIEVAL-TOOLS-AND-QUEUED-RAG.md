# Retrieval as a Tool & Queued RAG for Agents

> Source material: `full-stack-ai-with-python/rag/`, `rag_queue/`, and `generative-ai-mastery/Materials` vector store demos, LlamaIndex notebooks and DataFrame agents from [Nrish_Karik_SataDience](https://github.com/yash9614/Nrish_Karik_SataDience).

Agentic RAG treats retrieval as **one tool among many**. This guide covers how the reference RAG service is built, how it is moved behind a queue, and how agents choose between knowledge sources.

## 1. The base RAG service (`rag/chat.py`)

1. Load the embedding model (`text-embedding-3-large`).
2. Connect to an **existing** Qdrant collection (`QdrantVectorStore.from_existing_collection`, collection `learning_rag`). The collection is created earlier by `rag/index.py`.
3. `similarity_search(query)` returns chunks.
4. Build context that includes **page content, page number and file location** from metadata.
5. System prompt: answer only from context and point the user to the right page.

Agent lesson: a retrieval tool should return **content + source metadata**, so the agent can cite pages and the grader can judge relevance.

```python
from langchain_core.tools import tool

@tool
def search_docs(query: str) -> str:
    """Search the course PDF knowledge base. Returns passages with page numbers."""
    hits = vector_db.similarity_search(query=query, k=4)
    return "\n\n".join(
        f"[page {h.metadata.get('page_label')}] {h.page_content}" for h in hits
    )
```

Give the tool a clear docstring: the model uses it to decide **when** to retrieve.

## 2. Queued RAG with FastAPI + RQ (`rag_queue/`)

```mermaid
sequenceDiagram
    participant C as Client
    participant API as FastAPI
    participant Q as Redis/Valkey (RQ queue)
    participant W as RQ worker
    participant V as Qdrant
    participant L as LLM
    C->>API: POST /chat?query=...
    API->>Q: enqueue(process_query, query)
    API-->>C: {status: queued, job_id}
    W->>Q: take job
    W->>V: similarity search
    V-->>W: chunks + metadata
    W->>L: grounded prompt
    L-->>W: answer
    W->>Q: store result
    C->>API: GET /job-status?job_id=...
    API->>Q: fetch_job(job_id)
    API-->>C: {status, result}
```

Why queue agent work?

- LLM + retrieval calls can take seconds; queues keep the API responsive.
- Workers scale independently from the API.
- Retries and failure tracking live in the queue.

### Bugs in the reference implementation

| Issue | Effect | Fix |
|-------|--------|-----|
| `process_query` is declared `async def` | RQ workers call jobs synchronously; the result can be a coroutine object instead of the answer | Make the job a normal `def`, or run async code explicitly inside it |
| `/job-status` calls `job.return_value()` and always returns `{"result": ...}` | Unknown job ids crash (`job` is `None`); running jobs return `null` with no status | Check `job is None` → 404; return `job.get_status()` and error info |
| Redis port passed as string `"6379"` | Works in many versions but is not the documented type | Use integer `6379` |
| No timeout on jobs | Stuck jobs block workers | Set job timeouts and surface failures |

A safer status endpoint:

```python
from fastapi import HTTPException

@app.get("/job-status")
def get_result(job_id: str):
    job = queue.fetch_job(job_id=job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Unknown job_id")
    status = job.get_status()
    return {
        "job_id": job_id,
        "status": status,
        "result": job.return_value() if status == "finished" else None,
    }
```

The same pattern applies to agents: long-running agent tasks (multi-step research, document processing) can be queued, with clients polling job status.

## 3. Multi-source knowledge agents

An agent can route between sources:

| Source | Tool | Good for |
|--------|------|----------|
| Vector store (Chroma, Qdrant, Pinecone, Weaviate) | `search_docs` | Private documents, semantic questions |
| Keyword / hybrid search | BM25 + dense + RRF | Exact terms, IDs, names |
| Web search | search API tool | Current events, facts outside the corpus |
| Tables / DataFrames | DataFrame agent or SQL tool | Aggregations, counts, comparisons |
| Graph store | graph query tool | Relationships between entities |

```mermaid
flowchart TD
    Q[User question] --> R{Router / agent decision}
    R -->|documents| V[Vector / hybrid retrieval]
    R -->|tabular| D[DataFrame or SQL tool]
    R -->|current info| W[Web search]
    V --> G{Grade relevance}
    G -->|good| A[Generate answer with citations]
    G -->|weak, retries left| RW[Rewrite query] --> V
    G -->|still weak| W
    D --> A
    W --> A
```

LlamaIndex note: a **query engine** answers one-off questions over an index; a **chat engine** keeps conversation history. Either can be wrapped as a tool (`QueryEngineTool`) for an agent.

## 4. Data questions: DataFrame agents vs text-to-SQL

`Multi_dataframe_Agents.ipynb` creates agents over one or several pandas DataFrames:

```python
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent

agent = create_pandas_dataframe_agent(llm, df, verbose=True, allow_dangerous_code=True)
# Multiple DataFrames: pass a list; the agent sees df1, df2, ...
agent = create_pandas_dataframe_agent(llm, [df, df1, df2], verbose=True, allow_dangerous_code=True)
```

- The agent writes and **executes Python/pandas code** to answer ("How many rows are there?").
- `allow_dangerous_code=True` is required because that code runs on your machine. Treat user questions as untrusted; run in a sandbox, use read-only data, and never expose it to arbitrary users without isolation.
- For databases, a **text-to-SQL** tool with read-only credentials and query limits is often safer and scales better than loading tables into pandas.

## Practice

- [ ] Wrap Qdrant retrieval as a tool and let a ReAct agent decide when to call it.
- [ ] Fix the queued RAG worker and status endpoint; test unknown and pending job ids.
- [ ] Build a router that chooses between documents, web search and a DataFrame tool.
- [ ] Compare DataFrame agent answers with SQL queries on the same data.

## Interview Questions

1. Why should retrieval tools return metadata with content?
2. Why put long-running RAG or agent work behind a queue?
3. What happens if an RQ job is `async def`?
4. When should an agent fall back to web search?
5. What are the risks of DataFrame agents, and how do you mitigate them?
