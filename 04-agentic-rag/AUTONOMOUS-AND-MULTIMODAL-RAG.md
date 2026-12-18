# Autonomous RAG Patterns, Persistent RAG Memory & Multimodal RAG

> Synthesized from the Ultimate RAG Bootcamp unexplored notebooks (`3-COTRag.ipynb`, `4-Selfreflection.ipynb`, `5-QueryPlanningdecomposition.ipynb`, `6-Iterativeretrieval.ipynb`, `7-answersynthesis.ipynb`, `8-multiagent.ipynb`, `ragmemory.ipynb`, `1-multimodalopenai.ipynb`, and `0-DataIngestParsing/`), with **Groq + Hugging Face** open-weight drop-ins.

---

## 1. The Six Autonomous RAG Patterns in LangGraph

Autonomous RAG moves beyond a single retrieve-then-generate call by letting a LangGraph state machine **plan, retrieve iteratively, reflect, synthesize across heterogeneous sources, and delegate to specialist agents**.

| Pattern | Bootcamp Notebook | LangGraph State & Node Flow | Best Used When |
|---------|-------------------|-----------------------------|----------------|
| **1. Chain-of-Thought (CoT) RAG** | `3-COTRag.ipynb` | `RAGCoTState`: `plan_steps -> retrieve_per_step -> generate_answer` | Multi-part reasoning questions that need evidence for each intermediate step |
| **2. Self-Reflection RAG** | `4-Selfreflection.ipynb` | `RAGReflectionState`: `retrieve_docs -> generate_answer -> reflect_on_answer -> (pass: finalize | fail: retrieve_docs)` | High-stakes answers where unsupported claims must be caught before returning |
| **3. Query Planning & Decomposition** | `5-QueryPlanningdecomposition.ipynb` | `decompose_query -> retrieve_each_subquery -> merge_and_synthesize` | Comparative / compound queries (*"Compare A vs B on cost and latency"*) |
| **4. Iterative Retrieval** | `6-Iterativeretrieval.ipynb` | `IterativeRAGState`: `retrieve_docs -> generate_answer -> reflect_on_answer -> refine_query -> retrieve_docs` (bounded by `max_iterations`) | Broad or underspecified questions where the first retrieval reveals what terms to search next |
| **5. Multi-Source Answer Synthesis** | `7-answersynthesis.ipynb` | `MultiSourceRAGState`: parallel `retrieve_text`, `retrieve_yt`, `retrieve_wikipedia`, `retrieve_arxiv` $\to$ `synthesize_answer` | Research assistants combining private docs with live public sources |
| **6. Multi-Agent RAG** | `8-multiagent.ipynb` | Three topologies: **Network** (`Command(goto=...)`), **Supervisor** (specialist retriever tools), and **Hierarchical Teams** | Complex workflows needing specialized retrieval + writing + verification agents |

### Unified Autonomous RAG Loop

```mermaid
flowchart TD
    Q["Complex User Query"] --> PLAN["Query Planner / Decomposer<br/>(sub-queries + reasoning steps)"]
    PLAN --> RET["Multi-Source Retriever<br/>(Private Vector/BM25 + Web/ArXiv/Wiki)"]
    RET --> GEN["Draft Synthesizer<br/>(Grounded with Source Labels)"]
    GEN --> REF{"Self-Reflection Critic<br/>Complete & Grounded?"}
    REF -- "Yes" --> FIN["Finalize & Return Answer"]
    REF -- "No & iter < max_iterations" --> REFINE["Refine / Rewrite Missing Sub-Query"]
    REFINE --> RET
    REF -- "No & iter == max_iterations" --> ABST["Return Best Partial Answer + Gaps"]
```

### Conversational RAG with Persistent Memory (`ragmemory.ipynb`)
Instead of forcing retrieval on every chat turn (which wastes latency on *"Thanks!"* or *"Summarize what you just said"*), `ragmemory.ipynb` uses a clean 3-node LangGraph `MessagesState` loop backed by a checkpointer (`MemorySaver` / `PostgresSaver`):
1. **`query_or_respond`**: LLM bound to `retrieve` tool decides whether to answer directly from conversation memory or emit a tool call with a **standalone reformulated query**.
2. **`tools` (`ToolNode([retrieve])`)**: executes retrieval only when requested.
3. **`generate`**: combines the retrieved `ToolMessage` chunks with conversation history to write a grounded reply.

---

## 2. Multimodal RAG (PDFs with Images, Charts & Tables)

Standard PDF text loaders (`PyPDFLoader`) silently **discard charts, architecture diagrams, and scanned tables**. From `1-multimodalopenai.ipynb` and `49-Multimodal.pdf`, there are two proven Multimodal RAG architectures:

### Architecture A: Unified Cross-Modal Embedding Space (PyMuPDF + CLIP)
Used directly in `1-multimodalopenai.ipynb`:
1. Parse PDF pages with **PyMuPDF (`fitz`)** to extract text blocks *and* embedded images (`page.get_images()`).
2. Embed both text chunks and PIL images into the **exact same 512-dim vector space** using open-weight **`openai/clip-vit-base-patch32`** (`CLIPModel` + `CLIPProcessor` from Hugging Face).
3. Store both text and image vectors in one FAISS / pgvector index (with metadata `{"type": "text" | "image", "page": p}`).
4. At query time, embed the user's text query with CLIP (`embed_text`), retrieve top-$k$ mixed text + image hits, and pass both the retrieved text and base64 images to a Vision-Language Model (VLM).

### Architecture B: Multi-Vector Summary Retriever (Best for Dense Charts & Tables)
CLIP struggles with fine-grained numbers inside dense financial tables. For numeric charts and tables:
1. Extract raw images and tables (via `PyMuPDF` / `pdfplumber` / `unstructured`).
2. Generate a rich **text summary** of each table/chart using a VLM (e.g., Groq `meta-llama/llama-4-scout-17b-16e-instruct` or local `Qwen2.5-VL`).
3. Embed the **text summaries** in your standard text embedding model (`BAAI/bge-small-en-v1.5`), linked by `doc_id` to the raw image/HTML table in a document store.
4. Retrieve via summary similarity, then pass the **original raw table or image** to the answer VLM.

### Structured Ingestion Checklist (`0-DataIngestParsing/1–6`)

| Source Format | Bootcamp Notebook | Best-Practice Extraction Pattern |
|---------------|-------------------|----------------------------------|
| **PDFs** | `2-dataparsingpdf.ipynb` | `PyMuPDF` (`fitz`) for speed + layout/images; `pdfplumber` for bordered tables |
| **Word (.docx)** | `3-dataparsingdoc.ipynb` | `python-docx` / `Docx2txtLoader` preserving headings & table rows |
| **CSV & Excel** | `4-csvexcelparsing.ipynb` | Row-per-document with column headers injected into every row string (or SQL/DataFrame tool for aggregations!) |
| **JSON** | `5-jsonparsing.ipynb` | `JSONLoader` with `jq_schema` extracting semantic text + keeping IDs/dates in metadata |
| **SQL Databases** | `6-databaseparsing.ipynb` | Query live tables via read-only SQL tools for exact numbers; embed only unstructured text columns |

---

## 3. Open-Weight Drop-In Stack (Groq + Hugging Face)

- **Autonomous Planning / Reflection / Synthesis LLM:** `ChatGroq(model="llama-3.3-70b-versatile", temperature=0)`
- **Fast Sub-Query Router:** `ChatGroq(model="llama-3.1-8b-instant", temperature=0)`
- **Text Embeddings:** `HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5", encode_kwargs={"normalize_embeddings": True})`
- **Cross-Modal Image+Text Embeddings:** Local Hugging Face `CLIPModel.from_pretrained("openai/clip-vit-base-patch32")` (100% free, runs offline)
- **Multimodal Vision Answerer:** Groq Vision (`meta-llama/llama-4-scout-17b-16e-instruct`) or local Ollama `qwen2.5vl` / `llava`
