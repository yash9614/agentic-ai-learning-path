# Beyond Flat Vector RAG: Vectorless RAG (PageIndex), Cache-Augmented Generation (CAG) & GraphRAG

> Synthesized from unexplored bootcamp course-dump modules (`PageIndex_Vectorless_RAG_CrashCourse`, `Vectorless_vs_Traditional_RAG.pptx`, `cache_augment_generation.ipynb`, `89-90+CAG.pdf`, `graphdb/experiments.ipynb`, `graphdb/promptstatergies.ipynb`, and `Final+Graphdb.pdf`), with open-weight **Groq + Hugging Face** drop-in equivalents.

---

## 1. Choosing the Right Retrieval Paradigm

Flat chunk-and-embed vector RAG is no longer the only way to ground an LLM. Three specialized paradigms solve the exact cases where flat vector search struggles:

```mermaid
flowchart TD
    Q["Knowledge Grounding Problem"] --> SZ{"Corpus fits comfortably<br/>in model context / KV cache<br/>and changes rarely?"}
    SZ -- "Yes (e.g., < 50k tokens)" --> CAG["Cache-Augmented Generation (CAG)<br/>Preload into KV/Prompt Cache<br/>or Semantic Response Cache"]
    SZ -- "No" --> REL{"Needs multi-hop entity<br/>relationships or global<br/>corpus aggregation?"}
    REL -- "Yes" --> GRAPH["GraphRAG (Neo4j + Cypher /<br/>Entity-Relation + Vector Hybrid)"]
    REL -- "No" --> HIER{"Long structured docs<br/>(10-K filings, legal contracts,<br/>manuals with nested ToC/tables)?"}
    HIER -- "Yes" --> VLESS["Vectorless RAG (PageIndex)<br/>Hierarchical ToC Tree +<br/>LLM Reasoning Tree Search"]
    HIER -- "No (large heterogeneous KB)" --> TRAD["Hybrid Vector + BM25 + Rerank<br/>(Postgres pgvector / Qdrant)"]
```

---

## 2. Vectorless RAG (PageIndex — Reasoning-Based Tree Search)

### Core Idea
Traditional RAG chops a 200-page financial report into 500-character chunks, embeds them, and hopes top-$k$ cosine similarity catches the right fragments. That breaks **cross-references** (*"see Note 14 on page 82"*), splits **financial tables**, and confuses similarity with relevance.

**Vectorless RAG (PageIndex)** eliminates both chunking and vector databases:
1. **Build a Hierarchical Tree Index (Table of Contents):** Parse the document into nested nodes `{node_id, title, start_page, end_page, summary, children}` mirroring how a human analyst navigates a book.
2. **Compress the Tree for Reasoning:** Strip raw body text and pass only the lightweight ToC tree (titles + summaries + node IDs) to an LLM (`compress(nodes)`).
3. **LLM Tree Search (`llm_tree_search`):** The LLM reasons step-by-step over the ToC tree and returns the exact `node_ids` likely to hold the answer (plus optional domain expert hints via `llm_tree_search_with_expert`).
4. **Fetch Full Nodes & Answer:** Look up full section text with `find_nodes_by_ids(tree, target_ids)` and generate a grounded answer with exact section/page citations.

### Vectorless RAG vs Traditional Vector RAG

| Dimension | Traditional Vector RAG | Vectorless RAG (PageIndex) |
|-----------|------------------------|----------------------------|
| **Preprocessing** | Chunking + embedding + vector DB index | Hierarchical ToC tree extraction (JSON) |
| **Search Mechanism** | Geometric similarity ($\cos(\mathbf{q}, \mathbf{d})$ / HNSW) | Explicit LLM reasoning over document structure |
| **Complex Tables & Cross-Refs** | Often broken across chunk boundaries | Preserved intact inside section nodes |
| **Latency & Cost per Query** | Very fast (~10–50 ms ANN lookup) | Higher (1 extra LLM reasoning call over the ToC tree) |
| **Corpus Scale** | Millions of documents | Best for 1–50 deep, high-value documents (or **Hybrid**: vector DB picks top-3 docs $\to$ PageIndex navigates inside each doc!) |

### Open-Weight Drop-in with Groq

```python
import json
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

class TreeSelection(BaseModel):
    reasoning: str = Field(description="Why these sections contain the answer")
    node_ids: list[str] = Field(description="Exact node_id values to read in full")

def llm_tree_search(query: str, compressed_tree: list[dict]) -> TreeSelection:
    selector = llm.with_structured_output(TreeSelection)
    return selector.invoke(
        f"You are navigating a document Table of Contents.\n"
        f"Tree: {json.dumps(compressed_tree)}\n"
        f"Question: {query}\nSelect the minimal set of node_ids needed to answer."
    )
```

---

## 3. Cache-Augmented Generation (CAG)

From `cache_augment_generation.ipynb` and `89-90+CAG.pdf`, CAG covers **two complementary caching patterns**:

### Pattern A: Full-Context KV-Cache / Prompt-Cache Preloading (True CAG)
When your entire knowledge base fits comfortably inside the model's context window (e.g., 10k–100k tokens of product docs or API specs):
1. Preload the full corpus as a cached system prefix (KV-cache / provider prompt caching).
2. At query time, skip retrieval completely—answer directly from the cached KV state.
- **Advantages:** **Zero retrieval errors** (100% recall!), no chunking artifacts, single-pass inference, lower tail latency.
- **Limits:** Does not scale to millions of documents; stale if corpus updates every minute.

### Pattern B: LangGraph Semantic Response Cache (Hybrid CAG + RAG)
In `cache_augment_generation.ipynb`, a LangGraph `StateGraph` places a **semantic cache** in front of standard RAG:
`normalize_query -> semantic_cache_lookup -> (hit: respond_from_cache | miss: retrieve -> generate -> cache_write)`.

### Latency & Cost Model (verified in [`scripts/verify_advanced_rag_patterns.py`](../scripts/verify_advanced_rag_patterns.py))

Let $h \in [0, 1]$ be the cache hit rate, $L_{\text{hit}}$ be cached response latency, and $L_{\text{rag}}$ be full RAG latency:

$$E[L] = h \cdot L_{\text{hit}} + (1 - h) \cdot L_{\text{rag}}$$

For example, with $L_{\text{hit}} = 35\text{ ms}$, $L_{\text{rag}} = 900\text{ ms}$, and hit rate $h = 0.70$:
$$E[L] = 0.70(35) + 0.30(900) = 24.5 + 270 = 294.5\text{ ms} \quad (3.06\times \text{ faster!})$$

**Production rules for Semantic Caching:**
- Use a strict similarity threshold (e.g., $\cos(\mathbf{q}, \mathbf{q}_{\text{cached}}) \ge 0.92$) to avoid returning a cached answer for a subtly different question (*"refund for electronics"* vs *"refund for apparel"*).
- Attach a **TTL** and **document-version / RBAC scope key** (`(tenant_id, user_role, doc_version)`) so cached answers never leak across user permissions or outlive policy updates!

---

## 4. GraphRAG & Neo4j Knowledge Graphs

From `graphdb/experiments.ipynb`, `graphdb/promptstatergies.ipynb`, and `Final+Graphdb.pdf`:

### Why Flat Vector Search Fails on Multi-Hop & Global Questions
Consider two separate documents:
- Doc 1: *"Dr. Priya Nair leads the Robotics Lab at Acme Corp."*
- Doc 2: *"Acme Corp acquired VoltSense in 2025."*

Asking *"Which acquired startup is linked to Dr. Priya Nair's employer?"* requires a **2-hop join**: `(Priya Nair)-[:WORKS_AT]->(Acme Corp)-[:ACQUIRED]->(VoltSense)`. Neither document alone contains both entities, so flat cosine similarity frequently misses Doc 2.

### Neo4j + `GraphCypherQAChain` with Groq & Few-Shot Prompting

The bootcamp notebooks already use **`ChatGroq`** with `Neo4jGraph` and `GraphCypherQAChain`, and demonstrate a critical production fix in `promptstatergies.ipynb`: **raw zero-shot Cypher generation frequently hallucinates relationship names or directionality**. Adding a `FewShotPromptTemplate` with 3–5 verified `(question, cypher_query)` examples dramatically boosts Cypher accuracy:

```python
from langchain_community.graphs import Neo4jGraph
from langchain_groq import ChatGroq
from langchain.chains import GraphCypherQAChain
from langchain_core.prompts import FewShotPromptTemplate, PromptTemplate

graph = Neo4jGraph(
    url="neo4j+s://<your-instance>.databases.neo4j.io",
    username="neo4j",
    password="<from-env-never-hardcode>",
)
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

examples = [
    {
        "question": "Which startups were acquired by Priya Nair's employer?",
        "query": "MATCH (:Person {name: 'Priya Nair'})-[:WORKS_AT]->(c:Company)-[:ACQUIRED]->(s:Startup) RETURN s.name",
    }
]
example_prompt = PromptTemplate.from_template("User input: {question}\nCypher query: {query}")
cypher_prompt = FewShotPromptTemplate(
    examples=examples,
    example_prompt=example_prompt,
    prefix="You are a Neo4j expert. Use ONLY the provided schema:\n{schema}",
    suffix="User input: {question}\nCypher query:",
    input_variables=["question", "schema"],
)

chain = GraphCypherQAChain.from_llm(
    llm=llm,
    graph=graph,
    cypher_prompt=cypher_prompt,
    validate_cypher=True,       # deterministic syntax & relationship validation!
    allow_dangerous_requests=True,  # wrap with read-only DB role in production!
)
```

> **Security rule for Text-to-Cypher:** Always connect `GraphCypherQAChain` using a **read-only Neo4j database user** (no `DELETE`, `DETACH`, `MERGE`, or `SET` privileges) and enable `validate_cypher=True`.

### Hybrid Vector + GraphRAG
In production, combine both: use **vector search** to find entry-point entities or unstructured text passages, then run a **1–2 hop graph expansion** in Neo4j to pull connected entities, policies, or community summaries before generating the answer.

---

## Next Steps

- Continue to [AUTONOMOUS-AND-MULTIMODAL-RAG.md](AUTONOMOUS-AND-MULTIMODAL-RAG.md) for **CoT RAG, Self-Reflection, Iterative Retrieval, Multi-Agent RAG, Persistent RAG Memory, and Multimodal PDF/CLIP RAG**.
- Run `python3 scripts/verify_advanced_rag_patterns.py` to verify PageIndex traversal, CAG latency math, and 2-hop GraphRAG offline.
