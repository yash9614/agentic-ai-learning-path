# RAG Fundamentals: Embeddings, Vector Stores, Chunking & Query Transforms

> Synthesized from the Telusko Agentic AI Engineering course (`Embeddings and Vector Stores 26-09-2026` and `RAG Fundamentals and Production Techniques 27-09-2026`), with open-weight **Groq + Hugging Face** drop-in equivalents alongside OpenAI patterns.

---

## 1. Why Embeddings Exist (Meaning vs Keywords)

A traditional database matches exact strings. It cannot tell that `"I want my money back"` and `"Refunds are processed in 5 to 7 working days"` answer each other because they share zero useful keywords.

An **embedding model** maps text $x$ to a dense vector $\mathbf{v} \in \mathbb{R}^d$ where semantic similarity becomes geometric proximity. Modern multilingual embedding models even place equivalent sentences across **English, Hindi, and Tamil** close together in the same vector space.

### Distance & Similarity Metrics

Given query vector $\mathbf{q} \in \mathbb{R}^d$ and document vector $\mathbf{d} \in \mathbb{R}^d$:

| Metric | Formula | Range | When to Use |
|--------|---------|-------|-------------|
| **Cosine Similarity** | $$\cos(\mathbf{q}, \mathbf{d}) = \frac{\mathbf{q} \cdot \mathbf{d}}{\|\mathbf{q}\|_2 \|\mathbf{d}\|_2}$$ | $[-1, 1]$ (higher = closer) | Default for text embeddings; invariant to vector length |
| **Cosine Distance** | $$d_{\cos}(\mathbf{q}, \mathbf{d}) = 1 - \cos(\mathbf{q}, \mathbf{d})$$ | $[0, 2]$ (lower = closer) | pgvector `<=>` operator, Chroma cosine space |
| **Dot Product (Inner Product)** | $$\mathbf{q} \cdot \mathbf{d} = \sum_{i=1}^{d} q_i d_i$$ | $(-\infty, \infty)$ | Fast when vectors are already L2-normalized ($\|\mathbf{v}\|_2 = 1 \implies \mathbf{q}\cdot\mathbf{d} = \cos(\mathbf{q},\mathbf{d})$) |
| **Euclidean (L2) Distance** | $$\|\mathbf{q} - \mathbf{d}\|_2 = \sqrt{\sum_{i=1}^{d} (q_i - d_i)^2}$$ | $[0, \infty)$ | Default in Chroma if space is unspecified; for unit vectors, $\|\mathbf{q}-\mathbf{d}\|_2^2 = 2(1 - \cos(\mathbf{q}, \mathbf{d}))$ |

**Worked numerical check** (verified in [`scripts/verify_rag_concepts.py`](../scripts/verify_rag_concepts.py)):
- Let $\mathbf{q} = [1, 1, 0]$, $\mathbf{d}_1 = [2, 2, 0]$ (same direction, twice as long), and $\mathbf{d}_2 = [0, 0, 1]$ (orthogonal).
- $\cos(\mathbf{q}, \mathbf{d}_1) = \frac{4}{\sqrt{2}\cdot\sqrt{8}} = 1.0$, whereas Euclidean distance $\|\mathbf{q} - \mathbf{d}_1\|_2 = \sqrt{2} \approx 1.4142$.
- $\cos(\mathbf{q}, \mathbf{d}_2) = 0.0$.
- After L2 normalization ($\hat{\mathbf{q}} = [0.7071, 0.7071, 0]$), dot product equals cosine similarity ($1.0$), and $\|\hat{\mathbf{q}} - \hat{\mathbf{d}}_2\|_2^2 = 2.0 = 2(1 - 0)$.

### Matryoshka Dimensionality Reduction

Models trained with Matryoshka Representation Learning (e.g., `text-embedding-3-small` or `nomic-embed-text-v1.5`) pack the most important semantic signal into the earliest dimensions, allowing you to truncate from $1536 \to 256$ dims for $6\times$ less vector storage and faster ANN search with minimal recall drop:

```python
# OpenAI (paid API)
from langchain_openai import OpenAIEmbeddings
short_emb = OpenAIEmbeddings(model="text-embedding-3-small", dimensions=256)

# Free / Local Open-Weight Drop-in (Hugging Face + sentence-transformers)
from langchain_huggingface import HuggingFaceEmbeddings
local_emb = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-en-v1.5",           # 384 dims, fast & strong English
    encode_kwargs={"normalize_embeddings": True},  # unit vectors -> dot == cosine
)
# For multilingual (English / Hindi / Tamil):
# model_name="intfloat/multilingual-e5-small"      # 384 dims, prefix "query: " / "passage: "
```

> **Rule of thumb:** Always use the **exact same embedding model** (and dimension setting) at indexing time and query time. Mixing models produces meaningless distances.

---

## 2. Vector Indexes & Vector Stores

Brute-force (Flat) search is $O(N \cdot d)$ per query—exact, fine up to ~50k chunks. Beyond that, vector stores use Approximate Nearest Neighbor (ANN) indexes:

| Index | How It Works | Trade-Off |
|-------|-------------|-----------|
| **Flat (Exact)** | Compares query against every vector | 100% recall, linear latency |
| **HNSW** (Hierarchical Navigable Small World) | Multi-layer proximity graph; greedy hop from coarse top layer to dense bottom layer | Very high recall & low latency; higher RAM usage (`pgvector` `USING hnsw`, Qdrant, Chroma) |
| **IVFFlat / IVF-PQ** | Clusters vectors into $k$ Voronoi cells via k-means; searches only `nprobe` nearest cells (+ optional Product Quantization compression) | Lower memory than HNSW; requires training step and tuning `nprobe` |

### Choosing a Vector Store

| Store | Best For | Built-in Hybrid (BM25/FTS) + SQL ACL? |
|-------|----------|---------------------------------------|
| **Chroma** | Local prototyping, notebooks, small persisted collections (`persist_directory`, `collection_name`) | Metadata filters only (no native SQL RBAC/FTS) |
| **FAISS** | In-memory ultra-fast research / offline pipelines | Index only (you manage metadata & persistence) |
| **PostgreSQL + pgvector** | Production enterprise apps needing **ACID transactions, SQL RBAC, HNSW, and `TSVECTOR` hybrid search in one DB** | Yes (used in Telusko Module 5) |
| **Qdrant / Weaviate / Milvus** | Dedicated high-scale vector clusters with payload filtering & sparse+dense vectors | Yes (dedicated vector DBs) |

---

## 3. End-to-End Ingestion & Retrieval Architecture

```mermaid
flowchart LR
    subgraph Ingestion["Offline Ingestion Pipeline"]
        D["Source Docs<br/>(MD, PDF, HTML)"] --> L["Load + Attach Metadata<br/>(source, department, version)"]
        L --> S["Chunking / Splitting<br/>(Recursive, Header, Semantic)"]
        S --> E["Embedding Model<br/>(bge-small / e5 / OpenAI)"]
        E --> V[("Vector Store + FTS<br/>(Chroma / pgvector)")]
    end

    subgraph QueryTime["Online Query Pipeline"]
        Q["User Question"] --> QT["Query Transform<br/>(Rewrite / Multi-Query / HyDE)"]
        QT --> EQ["Embed Query<br/>(same model!)"]
        EQ --> R["Retrieve Top-k<br/>(Similarity / MMR / Hybrid)"]
        V --> R
        R --> P["Prompt Context<br/>(Numbered Chunks + Citations)"]
        P --> LLM["LLM (Groq Llama 3.3 / OpenAI)"]
        LLM --> A["Grounded Answer"]
    end
```

---

## 4. Chunking Strategies Compared

Chunking is often the **highest-leverage knob** in RAG. Too small loses surrounding conditions (e.g., an exception clause 2 sentences down); too large dilutes the embedding vector and wastes context window tokens.

| Strategy | How It Splits | Pros | Cons / Pitfalls |
|----------|--------------|------|-----------------|
| **Fixed Character (`CharacterTextSplitter`)** | Hard character count with a single separator | Simple, predictable sizes | Cuts mid-sentence or mid-paragraph; breaks numeric tables & rules |
| **Recursive Character (`RecursiveCharacterTextSplitter`)** | Tries separators in order: `["\n\n", "\n", ". ", " ", ""]` | Preserves paragraphs & sentences; strong default (`chunk_size=300–800`, `overlap=10–20%`) | Ignores semantic topic shifts inside long prose |
| **Structure / Markdown Header (`MarkdownHeaderTextSplitter`)** | Splits on `#`, `##`, `###` and stores headings in metadata | Keeps each policy section intact; ideal for docs & runbooks | Still needs a secondary recursive split if a single section is huge |
| **Parent-Child (Small-to-Big)** | Embeds small child chunks (~200 chars) for sharp retrieval, returns parent section (~1200 chars) to the LLM | High retrieval precision **and** rich generation context | Slightly more storage/lookup complexity |
| **Contextual Retrieval** | Prepends a short document+section summary to every chunk before embedding & BM25 indexing | Prevents orphan chunks like `"It expires in 30 days"` from losing what `"It"` refers to | Extra one-time LLM cost at ingestion |

### Telusko Chunk-Size Lesson

In Telusko's `splitter.py` and `chunking.py`, testing `(150, 0)`, `(300, 50)`, and `(1000, 100)` on policy markdown files demonstrates two classic failure modes:
1. **Zero overlap (`overlap=0`)** drops facts that sit right on a chunk boundary.
2. **Oversized chunks (`1000+`)** pack multiple unrelated policy rules into one vector, lowering similarity scores for specific questions.

---

## 5. Retrieval Strategies & Query Transformations

### Retrieval Modes

1. **Top-$k$ Similarity Search**: returns the $k$ closest chunks. Fast, but can return near-duplicate chunks from the same paragraph.
2. **MMR (Maximal Marginal Relevance)**: balances relevance to the query with diversity among already-selected chunks:
   $$\text{MMR} = \arg\max_{d_i \in R \setminus S} \left[ \lambda \cdot \text{Sim}(d_i, q) - (1 - \lambda) \cdot \max_{d_j \in S} \text{Sim}(d_i, d_j) \right]$$
   where $\lambda \in [0, 1]$ (`lambda_mult=0.5` balances relevance and diversity; `fetch_k=20` pulls candidates first, then selects `k=4`).
3. **Score Threshold (`similarity_score_threshold`)**: refuses to pass low-relevance garbage into the prompt when the knowledge base does not cover the question.

### Query Transformations (from Telusko `queryrewriting`)

| Technique | Problem It Solves | Pattern |
|-----------|------------------|---------|
| **Conversational Rewrite** | Follow-ups like `"What about international ones?"` fail standalone vector search | Rewrite using chat history into a self-contained query (`"What is the international shipping policy?"`) |
| **Multi-Query Retrieval** | User vocabulary differs from doc vocabulary (`"money back"` vs `"refund eligibility"`) | Structured LLM call (`Variations(queries: list[str])`) generates 3 phrasings, runs search for all 4, deduplicates by chunk content |
| **HyDE (Hypothetical Document Embeddings)** | Short questions embed differently from long declarative policy paragraphs | Ask LLM to draft a short hypothetical answer, embed *that* draft, retrieve real chunks, then answer strictly from the real chunks |
| **Step-Back Prompting** | Overly specific questions miss high-level governing rules | Generate a broader conceptual question and retrieve both specific + general context |
| **Query Decomposition** | Multi-hop questions (`"Compare refund window for electronics vs apparel"`) | Split into sub-questions, retrieve per sub-question, synthesize |

### Open-Weight Drop-in: Multi-Query + Basic RAG with Groq & Hugging Face

```python
import os
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 1. Free local embeddings (no paid API key needed)
embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-en-v1.5",
    encode_kwargs={"normalize_embeddings": True},
)

# 2. Free-tier open-weight LLM via Groq (set GROQ_API_KEY in .env)
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

class Variations(BaseModel):
    queries: list[str] = Field(description="Three alternative search phrasings")

variation_model = llm.with_structured_output(Variations)

def multi_query_search(store: Chroma, question: str, k: int = 3):
    alts = variation_model.invoke(
        f"Write 3 different search queries preserving the exact meaning.\nQuestion: {question}"
    )
    merged = {}
    for q in [question, *alts.queries]:
        for doc in store.similarity_search(q, k=k):
            merged.setdefault(doc.page_content, doc)
    return list(merged.values())
```

---

## Next Steps

- Continue to [PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md](PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md) for **BM25 + RRF hybrid retrieval**, **reranking**, **citation verification**, **Corrective/Adaptive RAG**, and **RAG evaluation metrics**.
- Run the offline verification script: `python3 scripts/verify_rag_concepts.py`.
