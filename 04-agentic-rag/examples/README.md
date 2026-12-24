# Agentic RAG Examples

| File | What it shows |
|------|---------------|
| `01_corrective_rag_mini.py` | Mini corrective RAG graph: retrieve → grade → rewrite or generate |

## Run

```bash
pip install langgraph langchain-core langchain-groq langchain-openai
export GROQ_API_KEY=...
python 01_corrective_rag_mini.py
```

Swap `simple_retrieve` for a real vector store (pgvector, Chroma, etc.) and replace the keyword grader with an LLM structured grader for a production version.
