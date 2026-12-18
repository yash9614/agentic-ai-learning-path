# Production RAG: Hybrid Retrieval, Reranking, Citations, Corrective Loops & Evaluation

> Synthesized from Telusko Modules 3 & 4 (`RAG Evaluation and Production Techniques 03-10-2026` and `Building a Complete RAG Application 04-10-2026`). Every mathematical formula and scoring example below is verified offline in [`scripts/verify_rag_concepts.py`](../scripts/verify_rag_concepts.py).

---

## 1. Why Pure Vector Search Fails in Production

Dense vector search excels at paraphrases (`"money back"` $\to$ `"refund"`), but **fails badly on exact identifiers**:
- Error codes (`ERR-402`, `E_AUTH_991`)
- Product SKUs, invoice numbers, version tags (`v2.4.1`)
- Rare proper nouns, acronyms, and legal clause numbers

In Telusko's `hybrid.py`, searching for an exact checkout error code from `error_codes.md` with dense embeddings alone often ranks generic troubleshooting paragraphs higher than the exact error code row. **Lexical search (BM25)** nails exact tokens immediately.

### BM25 Scoring (Lexical Retrieval)

For a query $Q$ and document $D$ of length $|D|$ (with average document length $\text{avgdl}$):

$$\text{BM25}(D, Q) = \sum_{t \in Q} \text{IDF}(t) \cdot \frac{f(t, D) \cdot (k_1 + 1)}{f(t, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$

where $k_1 \approx 1.5$ controls term-frequency saturation (so repeating a word 50 times doesn't dominate) and $b \approx 0.75$ normalizes for document length.

### Reciprocal Rank Fusion (RRF)

BM25 scores (unbounded positive floats) and cosine similarities ($[-1, 1]$) live on incompatible scales. **Reciprocal Rank Fusion** merges ranked lists using only their **rank positions** ($1, 2, 3, \dots$):

$$\text{RRF}(d) = \sum_{i \in \{\text{dense}, \text{bm25}\}} \frac{1}{k + \text{rank}_i(d)}$$

with smoothing constant $k = 60$ (standard default).

**Worked example** ($k = 60$):
- Document `A` ranks **#1 in BM25** and **#4 in Dense**:
  $$\text{RRF}(A) = \frac{1}{60 + 1} + \frac{1}{60 + 4} = 0.01639 + 0.01563 = 0.03202$$
- Document `B` ranks **#1 in Dense** and is **absent from BM25**:
  $$\text{RRF}(B) = \frac{1}{60 + 1} = 0.01639$$
- Result: `A` wins decisively because **consensus across both retrievers** outranks a single-retriever hit.

---

## 2. Self-Querying & Metadata Filtering

From Telusko's `metadatafilter.py`: instead of letting a semantic query search across HR, Finance, Engineering, and Support docs indiscriminately, extract a structured `SearchPlan` separating **what to search for** from **where to search**:

```python
from typing import Literal
from pydantic import BaseModel, Field

class SearchPlan(BaseModel):
    query: str = Field(description="Semantic search query focused on the topic only")
    team: Literal["support", "hr", "engineering", "security", "any"] = Field(
        description="Department metadata filter, or 'any' if unclear"
    )

# Works with ChatGroq(model="llama-3.3-70b-versatile", temperature=0).with_structured_output(SearchPlan)
# where = None if plan.team == "any" else {"team": plan.team}
# hits = store.similarity_search(plan.query, k=4, filter=where)
```

> **Important distinction:** Self-querying metadata filters improve **relevance**, NOT **security**. Never let the LLM decide access control—security filters must always come from the authenticated user's session/DB record (see [SECURE-ENTERPRISE-RAG-ARCHITECTURE.md](SECURE-ENTERPRISE-RAG-ARCHITECTURE.md)).

---

## 3. Two-Stage Retrieval: Retrieve Broadly, Rerank Precisely

Why rerank at all?
- **Bi-encoders** (embedding models) encode the chunk once at index time without knowing what question will be asked later.
- **Cross-encoders / Rerankers** read `(question, chunk)` **together** with full cross-attention, making relevance judgment dramatically sharper.

**Production pattern** (from Telusko `rerank.py`):
1. Retrieve top `k = 8–20` candidates cheaply via hybrid search.
2. Score each candidate with a reranker.
3. **Apply a minimum score cutoff** (e.g., `minimum_score = 3` out of 10) and keep top `3–4`. Never pass garbage chunks into the prompt just to fill `top_k`.

### Open-Weight Local Cross-Encoder vs LLM Reranker

| Reranker Option | Latency & Cost | Best For |
|-----------------|---------------|----------|
| **Local Cross-Encoder** (`BAAI/bge-reranker-base` or `cross-encoder/ms-marco-MiniLM-L-6-v2` via `sentence-transformers`) | Free, ~20–80 ms on CPU/GPU, private | Production open-weight stack (recommended default!) |
| **FlashRank** (`ms-marco-MiniLM-L-12-v2` ONNX) | Free, ultra-lightweight CPU | Fast local / container deployments without PyTorch GPU |
| **Structured LLM Reranker** (Groq `llama-3.1-8b-instant` or `gpt-4o-mini` with `Ratings` schema) | Fast on Groq free tier; ~200–500 ms | Complex reasoning/policy relevance where instructions matter |

```python
# Free local cross-encoder drop-in (no paid API)
from sentence_transformers import CrossEncoder

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

def rerank_local(question: str, chunks: list[str], top_k: int = 3, min_score: float = 0.0):
    scores = reranker.predict([(question, c) for c in chunks])
    ranked = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)
    return [(float(s), c) for s, c in ranked[:top_k] if s >= min_score]
```

---

## 4. Deterministic Citation Verification

Asking an LLM *"Did you hallucinate?"* is weak. Telusko's `citation.py` uses a much stronger pattern:
1. Force structured output: `GroundedAnswer(answer: str, citations: list[Citation])` where each `Citation` holds `chunk_number` and a **verbatim `quote`** from that chunk.
2. **Verify every quote deterministically in Python** by normalizing whitespace & case and checking substring membership:
   ```python
   def normalise(text: str) -> str:
       return " ".join(text.split()).lower()

   grounded = normalise(citation.quote) in normalise(chunk.page_content)
   ```
3. If any quote fails verification, **retry once** with an explicit reminder to copy the exact sentence character-for-character; if it still fails, flag the answer as ungrounded or abstain.

---

## 5. Adaptive & Corrective RAG Flow

From Telusko's `correctiveadptive.py`, combining **Adaptive RAG** (decide *whether* retrieval is needed) with **Corrective RAG** (grade chunks $\to$ rewrite query $\to$ bounded retry $\to$ abstain):

```mermaid
flowchart TD
    Q["User Question"] --> RT{"Adaptive Router<br/>needs_retrieval?"}
    RT -- "False (greeting/small talk)" --> DIRECT["Direct Short Reply"]
    RT -- "True (or in doubt)" --> HYB["Hybrid Search<br/>(BM25 + Dense + RRF)"]
    HYB --> RR["Rerank + Score Cutoff"]
    RR --> HI{"Top Rerank Score >= High Confidence?"}
    HI -- "Yes (skip extra grader call)" --> GEN["Generate Answer + Verbatim Citations"]
    HI -- "No" --> GR{"Grader LLM<br/>sufficient?"}
    GR -- "True" --> GEN
    GR -- "False & attempts < MAX" --> RW["Rewrite Query<br/>using grade.missing"]
    RW --> HYB
    GR -- "False & attempts == MAX" --> ESC["Abstain & Escalate<br/>(Never Guess!)"]
    GEN --> VER{"Deterministic Quote<br/>Substring Check"}
    VER -- "Pass" --> OUT["Return Grounded Answer + Citations"]
    VER -- "Fail (retry once)" --> GEN
```

**Key production rules from Telusko's loop:**
- *"When in doubt, answer `needs_retrieval = True`."* Answering from stale parametric memory instead of company docs is the worst failure mode.
- Always bound retries (`MAX_ATTEMPTS = 2` or `3`) to prevent infinite loops and runaway latency.
- **High-confidence short-circuit**: if the reranker scores the top chunk $\ge 8/10$, skip the separate grader LLM call to save latency and avoid second-guessing a strong hit.
- **Self-RAG** adds a post-generation self-critique step checking whether every sentence is supported by the retrieved context and whether the answer actually addresses the user's question.

---

## 6. RAG Evaluation Deep Dive

You cannot improve RAG by "eyeballing 3 questions." Evaluate **Retrieval** and **Generation** separately so you know *which* half is broken.

### A. Retrieval Metrics (Deterministic, No LLM Needed)

Given a golden test set of `(question, relevant_doc_ids)` and a ranked result list $R = [d_1, d_2, \dots, d_k]$:

| Metric | Formula | What It Measures |
|--------|---------|-----------------|
| **Precision@k** | $$\text{P@}k = \frac{|\{d \in R_{1..k} : d \in \text{Rel}\}|}{k}$$ | Fraction of retrieved top-$k$ chunks that are actually relevant (noise control) |
| **Recall@k** | $$\text{R@}k = \frac{|\{d \in R_{1..k} : d \in \text{Rel}\}|}{|\text{Rel}|}$$ | Fraction of all relevant chunks found in top-$k$ (coverage) |
| **MRR** (Mean Reciprocal Rank) | $$\text{MRR} = \frac{1}{|Q|} \sum_{q \in Q} \frac{1}{\text{rank}_q}$$ | How high the *first* relevant chunk appears (crucial for single-fact QA) |
| **NDCG@k** | $$\text{DCG@}k = \sum_{i=1}^{k} \frac{2^{\text{rel}_i} - 1}{\log_2(i + 1)}, \quad \text{NDCG@}k = \frac{\text{DCG@}k}{\text{IDCG@}k}$$ | Position-sensitive ranking quality with graded relevance ($0, 1, 2, 3$) |

**Worked example** (verified in [`scripts/verify_rag_concepts.py`](../scripts/verify_rag_concepts.py)):
- Relevant set: `{"d2", "d5"}` (2 relevant docs). Retrieved top-4: `["d1", "d2", "d3", "d5"]`.
- $\text{Precision@4} = 2/4 = 0.500$.
- $\text{Recall@4} = 2/2 = 1.000$.
- First relevant doc `d2` is at rank 2 $\implies \text{RR} = 1/2 = 0.500$.
- Binary DCG@4 $= \frac{1}{\log_2(3)} + \frac{1}{\log_2(5)} = 0.6309 + 0.4307 = 1.0616$; IDCG@4 $= \frac{1}{\log_2(2)} + \frac{1}{\log_2(3)} = 1.0 + 0.6309 = 1.6309 \implies \text{NDCG@4} = 0.6509$.

### B. Generation Metrics (RAGAS & LLM-as-Judge)

| Metric | Question It Answers | Failure Diagnosis |
|--------|--------------------|-------------------|
| **Faithfulness / Groundedness** | Are all claims in the answer supported by the retrieved context? | Low $\implies$ model is hallucinating from parametric memory; tighten prompt + add quote verification |
| **Answer Relevance** | Does the answer directly address the user's question? | Low $\implies$ answer is vague, off-topic, or over-refuses |
| **Context Precision** | Are the relevant chunks ranked near the top of the retrieved list? | Low $\implies$ add reranking or hybrid search |
| **Context Recall** | Did the retrieved chunks contain all facts needed for the ground-truth answer? | Low $\implies$ fix chunking, increase $k$, or add query rewriting |

### C. Telusko's A/B Eval Harness (`rageval.py`)

Always benchmark configuration changes against the exact same `TEST_SET`:
- **Config A (`weak`)**: fixed `CharacterTextSplitter`, `k=1`
- **Config B (`better`)**: `RecursiveCharacterTextSplitter`, `k=4`
- Track 3 numbers side-by-side: `relevance = X/N`, `grounded = Y/N`, `citation = Z/N`.
- Run your judge model at `temperature=0` with a strict Pydantic `Judgement` schema (works cleanly with Groq `llama-3.3-70b-versatile`!).

---

## Next Steps

- Continue to [SECURE-ENTERPRISE-RAG-ARCHITECTURE.md](SECURE-ENTERPRISE-RAG-ARCHITECTURE.md) for **Postgres + pgvector**, **pre-retrieval RBAC**, **document versioning**, **freshness warnings**, **PII/injection defense**, and **audit logging**.
- See also [`reference/RAGAS-METRICS.md`](../reference/RAGAS-METRICS.md) and run `python3 scripts/verify_rag_concepts.py`.
