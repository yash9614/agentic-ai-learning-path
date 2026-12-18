# LangSmith Evaluation, Vector Stores vs Vector Databases & Semantic Chunking

> Synthesized from previously unexplored bootcamp dump material: `1-rag_evaluation.ipynb`, `91-95+RAG+Evaluation.pdf`, `1-chromadb.ipynb`, `2-faiss.ipynb`, `3-Othervectorstores.ipynb`, `PineconeVectorDB.ipynb`, `Datastaxdb+(1).ipynb`, `23-+Vector+store+vs+Vector+Databases.pdf`, `1-semantichunking.ipynb`, and `33-Semantic+Chunking.pdf`. Open-weight **Groq + Hugging Face** equivalents are shown wherever the dump uses OpenAI.

---

## 1. LangSmith Evaluation Workflow (`1-rag_evaluation.ipynb`)

The evaluation slide frames evaluation in two halves:

1. **Chatbot evaluation:** which LLM module? ground truth? evaluation metrics?
2. **RAG evaluation:** how to create test datasets, run the RAG app on them, and measure RAG performance.

Both halves follow the same loop:

```mermaid
flowchart LR
    D["Golden Dataset<br/>(inputs + reference outputs)"] --> T["Target function<br/>ls_target / rag_bot"]
    T --> O["System outputs"]
    O --> E1["Correctness<br/>(vs reference)"]
    O --> E2["Concision<br/>(length heuristic)"]
    O --> E3["Relevance<br/>(answer vs question)"]
    O --> E4["Groundedness<br/>(answer vs retrieved docs)"]
    T --> R["Retrieved docs"]
    R --> E5["Retrieval relevance<br/>(docs vs question)"]
    E1 & E2 & E3 & E4 & E5 --> X["LangSmith experiment<br/>(compare prefixes / models)"]
```

### 1.1 Chatbot evaluation

1. **Create a dataset** with `client.create_dataset(name)` and `client.create_examples(...)`, where each example has `inputs={"question": ...}` and `outputs={"answer": ...}`.
2. **Define evaluators.** Two kinds appear in the notebook:
   - **LLM-as-a-judge correctness:** the judge sees the question, the reference answer and the predicted answer, and replies `CORRECT` or `INCORRECT`.
   - **Heuristic concision:** `len(response) < 2 * len(reference_answer)`. This is deterministic, free and catches rambling answers.
3. **Wrap the app** in a target function that maps dataset inputs to outputs: `ls_target(inputs) -> {"response": my_app(inputs["question"])}`.
4. **Run** `client.evaluate(ls_target, data=dataset_name, evaluators=[correctness, concision], experiment_prefix=...)`.
5. **Compare experiments.** The notebook runs the same dataset twice with different models (`experiment_prefix="openai-4o-mini-chatbot"` vs `"openai-4-turbo-chatbot"`). That is the core habit: change one variable and compare on a fixed dataset.

### 1.2 RAG evaluation: four judges, four different questions

| Evaluator | Compares | Needs reference answer? | Diagnoses |
|-----------|----------|-------------------------|-----------|
| **Correctness** | Response vs ground truth | Yes | End-to-end answer quality |
| **Relevance** | Response vs question | No | Off-topic or evasive answers |
| **Groundedness** | Response vs retrieved docs | No | Hallucinations not supported by context |
| **Retrieval relevance** | Retrieved docs vs question | No | Retriever brings back unrelated chunks |

The notebook uses structured grading schemas (`TypedDict` with `explanation` **before** the boolean) so the judge reasons step by step before committing to a grade. It wraps the RAG function with `@traceable()` so each run is recorded, and passes `metadata={"version": ...}` to label experiments.

**Open-weight judge on Groq:**

```python
from typing import TypedDict
from langchain_groq import ChatGroq

class GroundedGrade(TypedDict):
    explanation: str   # reasoning first
    grounded: bool

judge = ChatGroq(model="llama-3.3-70b-versatile", temperature=0).with_structured_output(GroundedGrade)
```

### 1.3 Judge pitfalls (interview favourites)

- **Lenient retrieval relevance:** the notebook's prompt says facts are relevant if they contain *any* keywords or semantic meaning related to the question. That makes the metric easy to pass. Pair it with deterministic Recall@k / MRR (see [PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md](PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md)).
- **Judge bias:** use `temperature=0`, ask for the explanation before the verdict, and spot-check a sample of grades by hand.
- **Small datasets:** 3–10 examples are fine for learning but too few to detect regressions. Grow the golden set from real failures.

Local offline evaluation (no LangSmith account) works the same way: loop over the dataset, call the target, apply the evaluators, and average the scores. The deterministic parts are verified in [`scripts/verify_bootcamp_round3.py`](../scripts/verify_bootcamp_round3.py).

---

## 2. Vector Store vs Vector Database (`23-+Vector+store+vs+Vector+Databases.pdf`)

| Dimension | Vector Store (e.g., FAISS) | Vector Database (e.g., Pinecone, Weaviate, Qdrant, Milvus, Astra DB) |
|-----------|----------------------------|---------------------------------------------------------------------|
| What it is | A lightweight library/tool focused on storing and searching vectors efficiently | A full-featured database system designed for vector data at scale |
| Core function | Similarity search: find the $k$ nearest neighbours to a query vector | Advanced search with filters, metadata queries, and database operations (CRUD) |
| Architecture | Usually runs in-memory or as a local file | Distributed system with replication, sharding, and high availability |
| Best for | Prototypes, research, small applications with < 1M vectors | Production systems, enterprise applications, billions of vectors |
| Scale | < 1M vectors | Billions |
| Setup time | Minutes | Hours/days |
| Query speed | Microseconds | Milliseconds |
| Features | Basic search | Full CRUD |
| Deployment | Local | Cloud |
| Examples | FAISS, Annoy, ChromaDB, ScaNN, NMSLIB | Pinecone, Weaviate, Qdrant, Milvus, Azure |

> The slide lists ChromaDB under vector stores. Chroma can also run as a client/server, so treat the table as the bootcamp's rule of thumb, not a strict taxonomy.

**The simple rule on the slide:** start with a vector store for prototyping and learning, and graduate to a vector database when you need production-scale features, reliability and advanced querying.

**Use a vector store when:** building a proof of concept, working with < 1 million vectors, needing the fastest possible search speed, having a limited budget, wanting full control over the implementation, or building embedded applications.

**Use a vector database when:** building production applications, needing to scale beyond millions of vectors, requiring high availability and reliability, needing advanced filtering and metadata search, having multiple users/tenants, or wanting managed infrastructure.

---

## 3. The Same Four Documents Across Five Stores

The dump reuses one tiny dataset (documents tagged `metadata={"source": "tweet"}` or `"news"`) across `InMemoryVectorStore`, FAISS, Chroma, Pinecone and Astra DB. That makes the shared API easy to compare:

| Operation | What it does |
|-----------|--------------|
| `vector_store.add_documents(documents)` | Embed and store `Document` objects with metadata |
| `similarity_search(query, k=..., filter={...})` | Return documents, optionally restricted by metadata |
| `similarity_search_with_score(query, k=...)` | Also return the similarity score |
| `as_retriever(search_type=..., search_kwargs=...)` | Wrap the store as a Runnable retriever |

Retriever modes shown:
- **Default similarity** with `search_kwargs={"k": 2}`.
- **Score threshold:** `search_type="similarity_score_threshold", search_kwargs={"k": 1, "score_threshold": 0.5}` (the Pinecone notebook uses `0.4`), combined with `filter={"source": "news"}`.
- **MMR:** `search_type="mmr"` for diversity.

| Store | Hosting | Setup in the dump | Notes |
|-------|---------|-------------------|-------|
| `InMemoryVectorStore` | In-process dict + NumPy cosine | `InMemoryVectorStore(embedding=...)` | Simplest; lost on exit; great for tests |
| FAISS | Local library/file | `FAISS.from_documents(chunks, embedding)` | Fast local similarity search |
| Chroma | Local / persisted | `Chroma.from_documents(...)` | Metadata filters, persistence |
| Pinecone | Managed cloud | `pc.create_index(name, dimension=1024, metric="cosine", spec=ServerlessSpec(...))` then `PineconeVectorStore(index=index, embedding=...)` | Paid service; dimension must match the embedding model |
| Astra DB | Managed cloud (Cassandra-based) | `AstraDBVectorStore(embedding=..., api_endpoint=..., collection_name=..., token=...)` | Paid service; keep tokens in `.env` |

**Free/open-weight equivalents:** for local development use FAISS, Chroma or `InMemoryVectorStore` with `HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")`. For a self-hosted production vector database, Qdrant or **PostgreSQL + pgvector** (see [SECURE-ENTERPRISE-RAG-ARCHITECTURE.md](SECURE-ENTERPRISE-RAG-ARCHITECTURE.md)) avoid managed-service costs.

**Common trap:** if the index dimension (e.g., `1024`) does not match the embedding model's output dimension, inserts fail. The Astra notebook requests `dimensions=1024` from the embedding model to match.

---

## 4. Semantic Chunking (`1-semantichunking.ipynb`, `33-Semantic+Chunking.pdf`)

The slide defines it: *semantic chunking splits a document into meaningful units (chunks) based on semantic similarity, not just by number of tokens or lines.* Good chunks are self-contained, contextually rich and logically separated.

**How it works:**
1. **Segment** the document into sentences or small paragraphs.
2. **Embed** each sentence.
3. **Measure similarity** between consecutive sentences (cosine).
4. **Split where similarity drops** below a threshold (the notebook's custom `ThresholdSematicChunker(threshold=0.7)`), or where the drop is large relative to the document (LangChain `SemanticChunker`).
5. **Group** consecutive similar sentences into chunks.

$$\text{boundary after sentence } i \iff \cos(e_i, e_{i+1}) < \tau$$

Unlike fixed-size splitting, semantic chunking uses **overlap = 0**, because boundaries fall between topics rather than in the middle of a sentence.

```python
from langchain_experimental.text_splitter import SemanticChunker
from langchain_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")   # free local drop-in
chunker = SemanticChunker(embeddings, breakpoint_threshold_type="percentile")
chunks = chunker.split_documents(docs)
```

The notebook then builds a modular RAG pipeline: chunks → FAISS → retriever → `RunnableMap` (`context` + `question`) → prompt → LLM → `StrOutputParser`, with the LLM set through `init_chat_model(model="groq:gemma2-9b-it")`.

| | Fixed / recursive | Semantic |
|-|-------------------|----------|
| Boundary | Size and separators | Topic change |
| Cost | Free, instant | One embedding per sentence |
| Chunk size | Predictable | Variable (add a max-size guard) |
| Best for | Most corpora | Documents with clear topic shifts, transcripts |

---

## Next Steps

- [HITL state, time travel & streaming](../05-human-in-the-loop/HITL-STATE-TIME-TRAVEL-AND-STREAMING.md)
- [Workflow patterns, Claude Code agents & tool serving](../06-workflows-and-routing/WORKFLOW-PATTERNS-CLAUDE-CODE-AND-TOOL-SERVING.md)
- Run `python3 scripts/verify_bootcamp_round3.py`
