# LangChain Runnables, Document Loaders, Splitters & External Retrievers

> Source: [sourangshupal/genai-langchain-tutorials](https://github.com/sourangshupal/genai-langchain-tutorials) (Sourangshu Pal, Krish Naik Academy) — `01_Introduction_and_Fundamentals`, `02_Document_Loaders`, `03_Text_Splitting_Strategies`, `05_Vector_Stores`, `08_External_Index_Retrievers`, `simple_rag_langchain`, `local_rag_ollama`. Builds on [LangChain Core Building Blocks](LANGCHAIN-CORE-BUILDING-BLOCKS.md).

This guide covers the LangChain pieces agents and RAG pipelines are assembled from, focusing on details not covered elsewhere in this repo: the **Runnable interface**, **loader choices and metadata**, **splitter choices**, and **retrievers over external sources**.

## 1. LangChain 1.0 package layout

| Package | Purpose | Example imports |
|---------|---------|-----------------|
| `langchain-core` | Core abstractions | `Document`, `ChatPromptTemplate`, `StrOutputParser`, `RunnableLambda` |
| `langchain` | High-level APIs such as `create_agent` | `from langchain.agents import create_agent` |
| `langchain-community` | Community integrations | `PyPDFLoader`, `CSVLoader`, `WikipediaRetriever` |
| `langchain-openai`, `langchain-google-genai`, `langchain-ollama` | Provider integrations | `ChatOpenAI`, `OpenAIEmbeddings`, `ChatOllama` |
| `langchain-text-splitters` | Splitters | `RecursiveCharacterTextSplitter` |
| `langchain-classic` | Legacy APIs kept for compatibility | `AgentExecutor`, `create_react_agent`, `RetrievalQA` |

Many online tutorials use older imports (`from langchain.agents import initialize_agent`, `LLMChain`). If an import fails, check which package and LangChain version the tutorial targets.

## 2. Documents and metadata

A `Document` has `page_content` (text) and `metadata` (a dict such as `source`, `page`, `category`).

```python
from langchain_core.documents import Document

doc = Document(
    page_content="RAG combines retrieval and generation.",
    metadata={"source": "intro.txt", "category": "AI"},
)
```

Metadata matters for **citations**, **filtering**, **debugging retrieval**, and **access control**. Preserve it through splitting: `split_documents` copies metadata to each chunk.

## 3. The Runnable interface and LCEL

Every chain component is a **Runnable** with the same methods:

| Method | Purpose |
|--------|---------|
| `.invoke(x)` | One input |
| `.batch([x1, x2])` | Many inputs (can run in parallel) |
| `.stream(x)` | Stream output chunks |
| `.ainvoke` / `.abatch` / `.astream` | Async versions |

```python
from langchain_core.runnables import RunnableLambda

upper = RunnableLambda(lambda t: t.upper())
prefix = RunnableLambda(lambda t: f"RESULT: {t}")
chain = upper | prefix
print(chain.invoke("hello langchain"))   # RESULT: HELLO LANGCHAIN
```

`RunnableLambda` wraps any Python function so it can be piped. Useful for formatting retrieved documents or small transformations between steps.

### Runnable dictionaries, `RunnablePassthrough`, `RunnableParallel`

A dict of runnables builds several inputs at once:

```python
from langchain_core.runnables import RunnablePassthrough

rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt | llm | StrOutputParser()
)
answer = rag_chain.invoke("What is RAG?")
```

- `RunnablePassthrough()` forwards the input unchanged (here, the question string).
- `retriever | format_docs` retrieves documents and turns them into context text.
- `RunnableParallel` runs branches on the same input and returns a dict of results — useful for multi-source retrieval.

```mermaid
flowchart LR
    Q[Question string] --> D{"dict"}
    D -->|context| R[retriever]
    R --> F[format_docs]
    D -->|question| P[RunnablePassthrough]
    F --> PR[Prompt]
    P --> PR
    PR --> L[LLM]
    L --> S[StrOutputParser]
    S --> A[Answer]
```

The reference's notebook 01 compares a manual RAG implementation (50+ lines with raw SDKs and FAISS) with this LCEL version (about 10 lines).

## 4. Document loaders

Loaders turn files and sources into `Document` objects.

| Loader | Input | Notes |
|--------|-------|-------|
| `PyPDFLoader` | PDF | One document per page; metadata includes `source`, `page` |
| `CSVLoader` | CSV | One document per row; `source_column` sets metadata source |
| `JSONLoader` | JSON | Uses **jq** expressions, e.g. `.articles[]` or `.articles[].content`; needs `jq` |
| `UnstructuredHTMLLoader` | Local HTML | Extracts text |
| `WebBaseLoader` | URLs | Makes HTTP requests; pages include navigation/boilerplate |
| `TextLoader` | TXT / Markdown | Plain text |
| `DirectoryLoader` | Folder | Applies a loader to many files by glob |

- `.load()` returns all documents; `.lazy_load()` yields them one at a time — better for large PDFs or many files.
- PDF pages can be empty (scanned images) — filter empty documents.
- Web pages often contain menus and footers; clean them or retrieval quality suffers.

## 5. Text splitters

| Splitter | How it splits | Use |
|----------|---------------|-----|
| `RecursiveCharacterTextSplitter` | Tries separators in order (paragraphs → lines → sentences → words) | Default for most text |
| `CharacterTextSplitter` | One separator | Simple, predictable structure |
| `RecursiveCharacterTextSplitter.from_language(Language.PYTHON, ...)` | Code-aware separators | Source code |
| `HTMLHeaderTextSplitter` | By HTML headings | Keep sections together with header metadata |
| `RecursiveJsonSplitter` | JSON structure | Nested JSON |
| `TokenTextSplitter` | By tokens | Respect model token limits |

**Overlap** repeats some text between neighbouring chunks so ideas split across boundaries are not lost. Larger chunks keep more context but dilute relevance; smaller chunks retrieve precisely but may miss context.

## 6. Vector stores (quick recap)

Notebook 05 compares `InMemoryVectorStore` (simple, lost on exit), **FAISS** (fast local index, saved to disk), and **Chroma** (persistent, easy). Loading a saved FAISS index requires `allow_dangerous_deserialization=True` because it unpickles data — only load indexes you created or trust.

## 7. External index retrievers

Retrievers are Runnables that take a query and return documents. External retrievers query **outside sources** instead of your own vector store:

| Retriever | Source | Good for | Limits |
|-----------|--------|----------|--------|
| `ArxivRetriever` | arXiv papers | Academic / research questions | Abstracts or papers only; API latency |
| `WikipediaRetriever` | Wikipedia | General knowledge, definitions | May be outdated; multilingual via `lang` |
| `TavilySearchAPIRetriever` | Web search | Current events, recent info | Needs `TAVILY_API_KEY`; cost per call |

```python
from langchain_community.retrievers import WikipediaRetriever

wiki = WikipediaRetriever(top_k_results=2)

rag_chain = (
    {"context": wiki | format_docs, "question": RunnablePassthrough()}
    | prompt | llm | StrOutputParser()
)
```

**Multi-source RAG** combines retrievers with `RunnableParallel`, then merges results:

```python
from langchain_core.runnables import RunnableParallel, RunnableLambda

multi = RunnableParallel(wiki=wiki, arxiv=arxiv) | RunnableLambda(merge_docs)
multi_rag_chain = (
    {"context": multi | format_docs, "question": RunnablePassthrough()}
    | prompt | llm | StrOutputParser()
)
```

Best practices from the notebook:

- Handle errors from external APIs gracefully.
- Limit the number of documents (cost and latency).
- Cache repeated queries.
- Keep source attribution in answers.
- Combine external retrievers (general knowledge) with vector-store retrievers (your private data).
- Treat retrieved web content as untrusted: it can contain prompt injection.

Agents can use these retrievers as **tools**, letting the model decide when to search arXiv, Wikipedia or the web.

## 8. Local RAG with Ollama

`local_rag_ollama.ipynb` builds an offline RAG pipeline: PDF → split → **Ollama embeddings** (`nomic-embed-text` or `embeddinggemma`) → **Chroma** with `persist_directory` → retriever → **`ChatOllama`** (`gemma3:1b`) → LCEL RAG chain. It also compares embedding models. Local RAG keeps data on your machine, at the cost of running and tuning local models.

## Practice

- [ ] Build a chain of `RunnableLambda`s and run it with `invoke`, `batch` and `stream`.
- [ ] Load PDF, CSV and JSON files and inspect metadata.
- [ ] Compare `RecursiveCharacterTextSplitter` with and without overlap.
- [ ] Build a Wikipedia-backed RAG chain, then a multi-source chain.
- [ ] Wrap an external retriever as an agent tool.

## Interview Questions

1. What methods does the Runnable interface provide?
2. What do `RunnablePassthrough` and `RunnableParallel` do in a RAG chain?
3. `.load()` vs `.lazy_load()`?
4. When would you use an external retriever instead of your own vector store?
5. Why is `allow_dangerous_deserialization=True` needed for FAISS, and what is the risk?

**Next:** [LangChain Agents: ReAct to Deep Agents](../03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md)
