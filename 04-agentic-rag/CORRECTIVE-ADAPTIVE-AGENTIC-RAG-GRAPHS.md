# Corrective, Adaptive & Agentic RAG as LangGraph Graphs

> Synthesized from the bootcamp dump notebooks `2-CorrectiveRAG.ipynb`, `4-AdaptiveRAG.ipynb`, `1-agenticrag.ipynb`, `1-AgenticRAG (1).ipynb` and the slides `35-39-RAGS.pdf`, `37.1-Corrective RAGs.pdf`, `25-58-Adaptive RAGs.pdf`, `28-62-Self Reflective RAG.pdf`. Earlier guides in this folder describe these patterns at a high level; this guide walks through the **actual graph nodes, structured graders and conditional edges** from the notebooks.

---

## 1. Family Overview (from the `35-39-RAGS` slides)

- **Agentic RAG:** an agent decides **when** and **where** to retrieve. The slides list the index choices available to the agent: a database, a vector database, the web, or **fail** (answer without retrieval / decline).
- **Adaptive RAG:** **query analysis** decides the route, combined with **active / self-corrective** RAG.
- **Corrective RAG:** evaluate retrieved documents, and if they are not relevant, refine the query and search the web. Listed benefits: accuracy, refinement, robustness.
- **Self-RAG:** the model reflects on retrieval, relevance and support with its own critique tokens.

All of these are built from the same components: **retriever**, **structured graders** (`with_structured_output`), **query rewriter**, **web search** (Tavily) and **conditional edges**.

---

## 2. Corrective RAG — `2-CorrectiveRAG.ipynb`

### Index
`WebBaseLoader` on three Lilian Weng posts (agents, prompt engineering, adversarial attacks) → `RecursiveCharacterTextSplitter.from_tiktoken_encoder(chunk_size=500, chunk_overlap=0)` → FAISS.

### Structured graders and chains
```python
class GradeDocuments(BaseModel):
    """Binary score for relevance check on retrieved documents."""
    binary_score: str = Field(description="Documents are relevant to the question, 'yes' or 'no'")

llm = ChatOpenAI(model="gpt-3.5-turbo-0125", temperature=0)
structured_llm_grader = llm.with_structured_output(GradeDocuments)
```

The grader prompt says a document is relevant if it *"contains keyword(s) or semantic meaning related to the question"*. Open-weight equivalent on Groq:

```python
from langchain.chat_models import init_chat_model
grader = init_chat_model("groq:llama-3.3-70b-versatile", temperature=0).with_structured_output(GradeDocuments)
```

- **Answer chain:** `hub.pull("rlm/rag-prompt") | llm | StrOutputParser()`.
- **Question re-writer:** converts the question *"to a better version that is optimized for web search"*.
- **Web search:** `TavilySearchResults(k=3)`.

### State and nodes
```python
class GraphState(TypedDict):
    question: str
    generation: str
    web_search: str          # "Yes" / "No"
    documents: List[str]
```

```python
def grade_documents(state):
    question, documents = state["question"], state["documents"]
    filtered_docs, web_search = [], "No"
    for d in documents:
        grade = retrieval_grader.invoke({"question": question, "document": d.page_content}).binary_score
        if grade == "yes":
            filtered_docs.append(d)
        else:
            web_search = "Yes"      # ANY irrelevant doc triggers web search
    return {"documents": filtered_docs, "question": question, "web_search": web_search}

def decide_to_generate(state):
    return "transform_query" if state["web_search"] == "Yes" else "generate"

def web_search(state):
    docs = web_search_tool.invoke({"query": state["question"]})
    web_results = Document(page_content="\n".join(d["content"] for d in docs))
    state["documents"].append(web_results)   # keeps the relevant local docs
    return {"documents": state["documents"], "question": state["question"]}
```

### Graph

```mermaid
flowchart TD
    S([START]) --> R["retrieve"]
    R --> G["grade_documents<br/>(per-doc yes/no)"]
    G -->|"all relevant<br/>(web_search = No)"| GEN["generate"]
    G -->|"any irrelevant<br/>(web_search = Yes)"| TQ["transform_query<br/>(rewrite for web search)"]
    TQ --> WS["web_search_node<br/>(append web results)"]
    WS --> GEN
    GEN --> E([END])
```

**Notebook details worth knowing for interviews:**
- The flag is set when **any** retrieved document is irrelevant, not only when all are. The printed message says *"ALL DOCUMENTS ARE NOT RELEVANT"*, but the code does not check that. Relevant local documents are kept and the web results are appended.
- `grade_documents` makes **one LLM call per document**. For 4 retrieved docs that is 4 grading calls; batch or use a local reranker score to save cost.
- There is no loop: after the web search the graph always generates, even if the web results are also poor.
- `web_search` mutates `state["documents"]` in place with `append`. That is harmless here, but mutating state can cause surprises with checkpointing or parallel branches; prefer returning a new list.

---

## 3. Adaptive RAG — `4-AdaptiveRAG.ipynb`

Adaptive RAG adds a **router** before retrieval and **self-correction** after generation.

### Router
```python
class RouteQuery(BaseModel):
    """Route a user query to the most relevant datasource."""
    datasource: Literal["vectorstore", "web_search"] = Field(
        ..., description="Given a user question choose to route it to web search or a vectorstore."
    )
question_router = route_prompt | llm.with_structured_output(RouteQuery)
```
The router prompt tells the model the vector store contains documents on agents, prompt engineering and adversarial attacks; everything else (or recent events) goes to web search. Extend `Literal` with `"none"` to allow answering directly without retrieval.

### Three graders
| Grader | Model | Question it answers |
|--------|-------|---------------------|
| `GradeDocuments` | `binary_score` | Is the retrieved document relevant to the question? |
| `GradeHallucinations` | `binary_score` | Is the answer grounded in the facts (`yes` = grounded)? |
| `GradeAnswer` | `binary_score` | Does the answer address the question? |

### Self-correction loop
```python
def grade_generation_v_documents_and_question(state):
    grounded = hallucination_grader.invoke({"documents": state["documents"], "generation": state["generation"]})
    if grounded.binary_score == "yes":
        useful = answer_grader.invoke({"question": state["question"], "generation": state["generation"]})
        return "useful" if useful.binary_score == "yes" else "not useful"
    return "not supported"
```

```mermaid
flowchart TD
    S([START]) --> RT{"route_question<br/>(RouteQuery)"}
    RT -- "web_search" --> WS["web_search"]
    RT -- "vectorstore" --> R["retrieve"]
    WS --> GEN["generate"]
    R --> GD["grade_documents"]
    GD -->|"at least one relevant doc"| GEN
    GD -->|"no relevant docs left"| TQ["transform_query"]
    TQ --> R
    GEN --> CHK{"grade_generation_v_documents_and_question"}
    CHK -- "useful" --> E([END])
    CHK -- "not supported<br/>(hallucination)" --> GEN
    CHK -- "not useful" --> TQ
```

**Differences from the Corrective RAG graph:**
- Adaptive RAG's `decide_to_generate` rewrites the query only when **no** relevant documents remain (`if not filtered_documents`).
- After rewriting, Adaptive RAG goes back to **retrieve** (a loop), whereas Corrective RAG goes to **web search** and then generates.
- Adaptive RAG's `web_search` **replaces** `documents` with the web results; Corrective RAG **appends** them to the relevant local docs.
- Adaptive RAG also grades the **generation** (grounded? useful?), which Corrective RAG does not.

**Practical safeguards:** add a `loop_count` or LangGraph `recursion_limit` so *"not supported" → generate* cannot loop forever; make graders return booleans or `Literal["yes","no"]` so unexpected strings cannot silently route the wrong way; compare the router with a cheaper heuristic for obvious cases.

---

## 4. Agentic RAG — `1-agenticrag.ipynb` and `1-AgenticRAG (1).ipynb`

### Simple two-node version (`1-agenticrag.ipynb`)
Uses a **Pydantic state** and `init_chat_model("openai:gpt-4o")`:

```python
class RAGState(BaseModel):
    question: str
    retrieved_docs: List[Document] = []
    answer: str = ""

builder = StateGraph(RAGState)
builder.add_node("retriever", retrieve_docs)
builder.add_node("responder", generate_answer)
builder.set_entry_point("retriever")
builder.add_edge("retriever", "responder")
builder.add_edge("responder", END)
```

This is really a fixed pipeline expressed as a graph. The agentic behaviour appears in the tool-calling version.

### Tool-calling agentic RAG with grading and rewrite (`1-AgenticRAG (1).ipynb`)
- State: `AgentState` with `messages` (message history).
- `agent`: LLM bound to **two retriever tools** (blog retriever and a LangChain docs retriever), so the agent chooses which index to search.
- `retrieve`: `ToolNode([retriever_tool, retriever_tool_langchain])`.
- `grade_documents`: grades relevance and routes to `generate` or `rewrite`.
- `rewrite`: rewrites the **first** message (`messages[0].content`) with Groq `qwen-qwq-32b`, then goes back to `agent`.

```python
workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", tools_condition, {"tools": "retrieve", END: END})
workflow.add_conditional_edges("retrieve", grade_documents)
workflow.add_edge("generate", END)
workflow.add_edge("rewrite", "agent")
```

```mermaid
flowchart TD
    S([START]) --> A["agent<br/>(LLM + retriever tools)"]
    A -->|"tools_condition: tools"| RET["retrieve (ToolNode)"]
    A -->|"tools_condition: END"| E([END])
    RET -->|"grade_documents: relevant"| GEN["generate"]
    RET -->|"grade_documents: not relevant"| RW["rewrite"]
    RW --> A
    GEN --> E
```

**Pitfalls:**
- `rewrite` reads `messages[0].content`. After a rewrite, the first message is still the original question, but if a later user turn is added to the conversation, index 0 is no longer the current question. Read the latest human message instead.
- Without a retry cap, `rewrite → agent → retrieve → rewrite` can loop; set a maximum number of rewrites.
- `tools_condition` lets the agent answer directly (route to `END`) when no retrieval is needed. That is the "fail"/skip index option from the slides.

---

## 5. Which Pattern When

| Situation | Pattern |
|-----------|---------|
| Corpus is trusted and questions are in-domain | Simple two-node RAG or agentic RAG with grading |
| Retrieved docs are sometimes off-topic and web fallback is allowed | Corrective RAG |
| Question mix includes chit-chat, in-domain and fresh/external questions | Adaptive RAG |
| Answers must be faithful and hallucination-checked | Adaptive / Self-RAG with hallucination + answer graders |
| Multiple indexes (different domains) | Agentic RAG with several retriever tools |

---

## Next Steps

- [Query Transforms and Retrieval Strategies](QUERY-TRANSFORMS-AND-RETRIEVAL-STRATEGIES.md)
- [LangSmith Evaluation, Vector Stores & Semantic Chunking](LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md)
- Run `python3 scripts/verify_bootcamp_round4.py`
