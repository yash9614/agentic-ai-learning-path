# Source Map — sourangshupal/genai-langchain-tutorials

Reference: [sourangshupal/genai-langchain-tutorials](https://github.com/sourangshupal/genai-langchain-tutorials) by Sourangshu Pal (Krish Naik Academy), inspected at commit `23965e6`.

## Reference contents

14 notebooks, a README, dependency files (`pyproject.toml`, `requirements.txt`, `uv.lock`), `.env.example` (placeholders only), `pdfs/` (3 PDFs), `sample_data/` (`api_response.json`, `blog_post.html`, `notes.txt`, `products.csv`), and `utils/` helper scripts.

## Mapping

| Reference file | Main topics | Where it went |
|----------------|-------------|---------------|
| `01_Introduction_and_Fundamentals.ipynb` | Package layout, `Document` + metadata, LCEL with `RunnableLambda`, `invoke`/`batch`/`stream`/`ainvoke`, prompt \| llm \| parser, manual vs LCEL RAG | [Runnables, Loaders & External Retrievers](../01-foundations-agents/LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md) §1–3 |
| `02_Document_Loaders.ipynb` | PDF, CSV, JSON (jq), HTML/web, text, `DirectoryLoader`, `load` vs `lazy_load` | Same guide §4 |
| `03_Text_Splitting_Strategies.ipynb` | Recursive, character, code-aware, HTML header, JSON, token splitters, overlap | Same guide §5; see also [RAG Fundamentals](../04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md) |
| `04_Embeddings_and_Vector_Representations.ipynb` | OpenAI / Gemini embeddings, similarity | Already covered in [RAG Fundamentals](../04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md) |
| `05_Vector_Stores.ipynb` | InMemory, FAISS save/load, Chroma, comparison | Same guide §6 |
| `simple_rag_langchain.ipynb` | PDF → split → embeddings → FAISS → retriever → LCEL RAG chain | Same guide §3 (RAG chain pattern) |
| `local_rag_ollama.ipynb` | Offline RAG: Ollama embeddings, Chroma persistence, `ChatOllama` | Same guide §8 |
| `08_External_Index_Retrievers.ipynb` | Arxiv, Wikipedia, Tavily retrievers, RAG chains, multi-source `RunnableParallel` | Same guide §7 |
| `06_AI_Agents_with_LangChain.ipynb` | Agent evolution, tools, legacy ReAct, `create_agent`, structured output, memory, middleware (HITL, summarization), streaming, architectures, DeepAgents, research capstone | [Agents: ReAct to Deep Agents](../03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md) |
| `02_fusion_retrieval.ipynb` | BM25 + vector fusion with min-max normalization and `alpha`; `EnsembleRetriever` | Overlaps [Production RAG](../04-agentic-rag/PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md); Q73 |
| `03_reranking.ipynb` | LLM reranker with structured score, custom `BaseRetriever`, cross-encoder reranking | Overlaps Production RAG; Q74 |
| `04_query_transformations.ipynb` | Query rewriting, step-back prompting, sub-query decomposition | Overlaps Production RAG; Q75 |
| `RAGAS_Metrics_Deep_Dive.ipynb`, `RAG_Evaluation_with_Ragas.ipynb` | Faithfulness, answer relevancy, context precision/recall, entity recall, noise sensitivity | [RAGAS Metrics](RAGAS-METRICS.md), Production RAG; Q76 |
| `utils/*.py` | Dataset prep, RAG evaluation, vector index benchmarks, visualisation | Helper code; not copied |

## Interview material

- [DEBUGGING-SCENARIOS.md — Part E](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-e--langchain-questions-from-the-sourangshu-pal-krish-naik-academy-tutorials): Q55–Q76 and Spot-the-Bug scenarios S34–S43.

## Pitfalls and notes found in the reference

- **`eval` in the calculator tool** (`06_AI_Agents_with_LangChain`): a character allow-list is applied first, but model-provided expressions are still evaluated with Python's `eval`. Use an AST-based arithmetic evaluator.
- **Relative data path in `lookup_product`**: reads `sample_data/products.csv` relative to the working directory; fails if run elsewhere.
- **Short keywords dropped**: `lookup_product` ignores words shorter than 4 characters, so "TV" or "USB" find nothing.
- **Legacy APIs**: `AgentExecutor`, `create_react_agent`, `RetrievalQA`, `LLMChain`, and `langchain_community` embeddings appear in notebooks; modern equivalents are `create_agent`, LCEL (`prompt | llm`), and provider packages.
- **FAISS loading**: `allow_dangerous_deserialization=True` unpickles data; only load trusted indexes. The simple RAG notebook also notes FAISS compatibility issues on some Python versions and suggests Chroma.
- **Deprecated retriever method**: the simple RAG notebook correctly notes using `retriever.invoke()` instead of `get_relevant_documents()` in LangChain 1.0+.
- **Committed bytecode**: `utils/__pycache__/*.pyc` files are committed; not copied.
- **Secrets**: `.env.example` contains placeholders only; one notebook markdown cell shows a placeholder `OPENAI_API_KEY=sk-...`. No real keys were found in tracked files. An untracked, git-ignored local `.env` existed in the working copy and was not copied.
