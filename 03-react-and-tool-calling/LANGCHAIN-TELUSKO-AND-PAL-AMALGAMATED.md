# LangChain: Telusko + Sourangshu Pal Amalgamated Guide

Combined practical notes from:
- Telusko Agentic AI Engineering with Python
- Sourangshu Pal (Krish Naik Academy) — `genai-langchain-tutorials`

Focus: what is most useful for building and interviewing.

---

## 1. Core Building Blocks (Both Sources)

| Concept | What it is | Best source |
|---------|------------|-------------|
| Document loaders | Turn files/URLs into `Document` objects | Pal (detailed loaders notebook) |
| Text splitters | Chunk documents with overlap | Pal + Telusko |
| Embeddings | Turn text into vectors | Both |
| Vector stores | Store and search embeddings | Both (FAISS, Chroma, etc.) |
| Retrievers | Interface for getting relevant documents | Both |
| Tools | Functions the model can call | Telusko (strong on agents) |
| Agents | LLM decides which tools to call | Telusko (LangGraph focus) |
| LCEL | Runnable composition with `\|` | Pal |

---

## 2. Retrieval Patterns (Pal Strength)

From Sourangshu Pal tutorials:

- **Fusion retrieval** — combine dense + sparse results
- **Reranking** — cross-encoder after initial retrieval
- **Query transformations** — expansion, decomposition, HyDE
- **External retrievers** — arXiv, Wikipedia, Tavily, etc.
- **RAGAS evaluation** — Faithfulness, Answer Relevancy, Context Precision/Recall

**Interview line:**  
“I improve retrieval with hybrid search, then rerank the top candidates before generation, and measure quality with RAGAS or a golden set.”

---

## 3. Agents & Tool Calling (Telusko Strength)

From Telusko:

- ReAct loop (reason → act → observe)
- `create_agent` / LangGraph tool nodes
- Middleware (dynamic tools, summarization, retries)
- Human-in-the-loop with interrupts
- Multi-agent patterns (supervisor, handoffs)
- MCP for external tools

**Interview line:**  
“I use LangGraph for agents so I can control the loop, add interrupts for approval, and persist state with a checkpointer.”

---

## 4. Practical Code Patterns

### Simple RAG chain (Pal style)

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

prompt = ChatPromptTemplate.from_template(
    "Answer from context only:\n{context}\n\nQuestion: {question}"
)

chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)
```

### Tool with schema (Telusko / modern LangChain)

```python
from langchain_core.tools import tool
from pydantic import BaseModel, Field

class SearchInput(BaseModel):
    query: str = Field(description="Search query")

@tool(args_schema=SearchInput)
def search_policy(query: str) -> str:
    """Search internal policy documents."""
    return "Policy snippet..."
```

---

## 5. What to Prioritize

| Priority | Topic | Why |
|----------|-------|-----|
| High | Tool calling + ReAct | Core of modern agents |
| High | RAG pipeline + citations | Most common project type |
| High | Hybrid retrieval + reranking | Differentiates from basic RAG |
| Medium | Query transformations | Improves retrieval quality |
| Medium | RAGAS / evaluation | Shows you measure quality |
| Medium | LangGraph interrupts | Production HITL |
| Lower | Legacy chains (`AgentExecutor`, `ConversationBufferMemory`) | Prefer modern LangGraph / `create_agent` |

---

## 6. Combined Learning Order

1. Loaders, splitters, embeddings, vector stores (Pal notebooks)
2. Simple RAG chain with citations
3. Tool calling and ReAct (Telusko)
4. LangGraph agent with checkpointer
5. Hybrid retrieval + reranking (Pal)
6. Evaluation with RAGAS or golden set
7. MCP for external tools (Telusko)
8. Human-in-the-loop interrupts

---

## Related Files in This Repo

- [LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md](LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md)
- [LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md](LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md)
- [LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md](LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md)
- [../reference/TELUSKO-MUST-KNOW-EXAMPLES.md](../reference/TELUSKO-MUST-KNOW-EXAMPLES.md)
- [../reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md](../reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md)
