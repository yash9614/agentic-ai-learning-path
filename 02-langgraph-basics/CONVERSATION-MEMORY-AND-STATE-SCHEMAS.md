# Conversation Memory, History Trimming & State Schemas

> Synthesized from the bootcamp dump notebooks `1-chatbots.ipynb` (message history, prompt templates, managing conversation history), `ragmemory.ipynb` (RAG with persistent memory using LangGraph, ReAct agent with persistent memory), `3-DataclassStateSchema.ipynb` and `4-pydantic.ipynb`. These details were not covered in earlier rounds.

---

## 1. Three Ways to Remember a Conversation

| Approach | Where history lives | Key in `config` | Typical use |
|----------|--------------------|--------------------|-------------|
| `RunnableWithMessageHistory` | A `BaseChatMessageHistory` (in-memory dict, Redis, SQL) | `session_id` | LCEL chatbot chains |
| LangGraph checkpointer (`MemorySaver`, SQLite, Postgres) | Graph checkpoints per thread | `thread_id` | LangGraph chatbots, RAG agents, HITL |
| Passing the full `messages` list yourself | The caller | — | Demos, stateless APIs |

```mermaid
flowchart LR
    U["User turn"] --> W["RunnableWithMessageHistory<br/>loads history for session_id"]
    W --> P["Prompt with MessagesPlaceholder('messages')"]
    P --> TR["Optional trim_messages"]
    TR --> M["Chat model (Groq / HF / OpenAI)"]
    M --> SV["Save input + output to history"]
    SV --> U2["Next turn"]
```

---

## 2. `RunnableWithMessageHistory` (`1-chatbots.ipynb`)

The notebook uses Groq (`ChatGroq(model="Gemma2-9b-It")`) as the chat model.

```python
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

store = {}
def get_session_history(session_id: str) -> BaseChatMessageHistory:
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]

with_message_history = RunnableWithMessageHistory(model, get_session_history)
```

Then it adds a prompt with a `MessagesPlaceholder`:

```python
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Answer all questions to the best of your ability in {language}."),
    MessagesPlaceholder(variable_name="messages"),
])
chain = prompt | model

with_message_history = RunnableWithMessageHistory(
    chain, get_session_history, input_messages_key="messages"
)
config = {"configurable": {"session_id": "chat4"}}
with_message_history.invoke(
    {"messages": [HumanMessage(content="Hi, I am Krish")], "language": "Hindi"},
    config=config,
)
```

Rules the notebook demonstrates:
- If the chain input has **several keys** (`messages` and `language`), you must set `input_messages_key="messages"` so the wrapper knows which value is the new message list.
- The same `session_id` continues a conversation; a new `session_id` starts an empty one. The notebook shows the bot recalling the user's name only within the same session.
- `store` is a plain dict, so history is lost when the process restarts. Use a persistent history backend in production.

---

## 3. Managing Conversation History with `trim_messages`

> *If left unmanaged, the list of messages will grow unbounded and potentially overflow the context window of the LLM.*

```python
from langchain_core.messages import trim_messages

trimmer = trim_messages(
    max_tokens=45,
    strategy="last",        # keep the most recent messages
    token_counter=model,    # count tokens with the chat model's tokenizer
    include_system=True,    # always keep the system message
    allow_partial=False,    # do not cut a message in half
    start_on="human",       # the trimmed window starts on a human message
)
```

Wire it into the chain before the prompt:

```python
from operator import itemgetter
from langchain_core.runnables import RunnablePassthrough

chain = (
    RunnablePassthrough.assign(messages=itemgetter("messages") | trimmer)
    | prompt
    | model
)
```

In the notebook, after trimming, the model still answers *"What ice cream do I like"* but can no longer answer *"what math problem did I ask"*, because the earlier turn was dropped. That trade-off is the point: trimming saves tokens but forgets old facts. Use `start_on="human"` so the window does not begin with an orphaned AI or tool message, which some providers reject.

**Other history strategies:** keep the last $N$ turns; summarize older turns into a running summary and keep recent turns verbatim; store long-term facts in a separate memory (vector store or key-value store) and retrieve them per turn.

---

## 4. Persistent RAG Memory with LangGraph (`ragmemory.ipynb`)

The notebook builds a conversational RAG agent over the Lilian Weng agents post (`chunk_size=1000, chunk_overlap=200`, FAISS with 63 vectors).

```python
@tool()
def retrieve(query: str):
    """Retrieve the information related to the query"""
    retrieved_docs = vector_store.similarity_search(query, k=2)
    serialized = "\n\n".join(
        f"Source: {doc.metadata}\nContent: {doc.page_content}" for doc in retrieved_docs
    )
    return serialized, retrieved_docs
```

(The tool returns content plus an artifact; declare `response_format="content_and_artifact"` on `@tool` for this.)

Graph: **`query_or_respond` → (`tools_condition`) → `tools` → `generate`**

1. `query_or_respond`: `llm.bind_tools([retrieve])` decides whether to call `retrieve` or answer directly (for example, replying to *"Hello"*).
2. `tools`: `ToolNode([retrieve])` runs retrieval.
3. `generate`: collects the most recent `ToolMessage`s by walking backwards through `state["messages"]` until a non-tool message, and answers from that context.

```python
memory = InMemorySaver()  # MemorySaver is the legacy alias
graph = graph_builder.compile(checkpointer=memory)
config = {"configurable": {"thread_id": "abc123"}}
```

Because the checkpointer stores the thread's messages, the follow-up *"Can you look up some common ways of doing it?"* is understood as referring to task decomposition from the previous turn. The notebook then prints the full conversation with `graph.get_state(config).values["messages"]`.

```mermaid
flowchart TD
    S([START]) --> Q["query_or_respond<br/>(LLM bound to retrieve tool)"]
    Q -->|"no tool call"| E([END])
    Q -->|"tool call"| T["tools: retrieve(query, k=2)"]
    T --> G["generate from recent ToolMessages"]
    G --> E
    CP[("MemorySaver<br/>thread_id = abc123")] -.-> Q
    CP -.-> G
```

The second part replaces the custom graph with the legacy prebuilt `create_react_agent(llm, [retrieve], checkpointer=memory)` (use `create_agent` in new code) on `thread_id = "def234"`. The agent can call `retrieve` **several times** in one turn, which the custom three-node graph does not do: for *"What is the standard method for Task Decomposition? Once you get the answer, look up common extensions of that method."* it retrieves, reads, then retrieves again.

| | Custom RAG graph | `create_react_agent` |
|--|------------------|------------------------|
| Retrieval per turn | At most one | Zero or more (multi-step) |
| Control over prompt / flow | Full | Less, unless customized |
| Memory | `MemorySaver` + `thread_id` | Same |

`session_id` (LCEL) and `thread_id` (LangGraph) play the same role: they separate one conversation from another.

---

## 5. State Schemas: TypedDict vs Dataclass vs Pydantic

`3-DataclassStateSchema.ipynb` notes that a state schema *"represents the structure and types of data that our graph will use"*, and that TypedDict annotations *"are type hints... used by static type checkers (like mypy) or IDEs"* but are **not enforced at runtime**.

The same small graph is built three ways: `playgame` → (`decide_play`, random 50/50) → `cricket` or `badminton`.

```python
# TypedDict: nodes receive a dict
class TypedDictState(TypedDict):
    name: str
    game: Literal["cricket", "badminton"]
state["name"]

# Dataclass: nodes receive an object
@dataclass
class DataClassState:
    name: str
    game: Literal["badminton", "cricket"]
state.name
graph.invoke(DataClassState(name="Krish", game="cricket"))
```

The revealing experiment in the notebooks is passing a wrong type:

| Schema | `invoke` with wrong type | Result in the notebook |
|--------|-----------------------------|------------------------|
| `TypedDict` | `graph.invoke({"name": 123})` | Runs; node concatenates / passes the int through, no error |
| Pydantic (`4-pydantic.ipynb`) | `graph.invoke({"name": 123})` | `ValidationError: Input should be a valid string [type=string_type, input_value=123, input_type=int]` |

| Feature | `TypedDict` | `@dataclass` | Pydantic `BaseModel` |
|---------|---------------|----------------|--------------------------|
| Node access | `state["key"]` | `state.key` | `state.key` |
| Runtime validation | No | No (unless you add it) | Yes |
| Defaults / constraints | Limited | Yes (dataclass defaults) | Rich (`Field`, validators) |
| Overhead | Lowest | Low | Validation cost |
| Best for | Most graphs, simple state | Attribute-style access without validation | Inputs from users/APIs, strict contracts |

Nodes still **return dicts** with the keys to update, whichever schema you choose.

---

## 6. AI News Pipeline App (`ainewsagentic/`) — implementation notes

The Streamlit app selects one of three graphs in `GraphBuilder.setup_graph(usecase)`: `Basic Chatbot`, `Chatbot With Web` (chatbot ↔ `ToolNode`), and `AI News`.

AI News is a linear pipeline: `fetch_news → summarize_news → save_result`.
- `fetch_news` reads the frequency from `state["messages"][0].content` and maps it: `daily → "d"`, `weekly → "w"`, `monthly → "m"`, `year → "y"` (Tavily `time_range`), with matching `days`.
- `summarize_news` asks the LLM for Markdown grouped by date (`### [Date]`, latest first, source links).
- `save_result` writes `./AINews/{frequency}_summary.md`.

Implementation details to be aware of:
- `summarize_news` and `save_result` copy data into `self.state` on the node object and return `self.state`. That shared object is not per request: concurrent users can overwrite each other's news. Prefer passing data only through graph state.
- `fetch_news` raises `KeyError` if the frequency text is not exactly one of the mapped words.
- `save_result` assumes the `./AINews` folder exists.

---

## Next Steps

- [State, Routing & Checkpointing](STATE-ROUTING-CHECKPOINTING.md)
- [HITL State, Time Travel & Streaming](../05-human-in-the-loop/HITL-STATE-TIME-TRAVEL-AND-STREAMING.md)
- Run `python3 scripts/verify_bootcamp_round4.py`

## Check Your Understanding

Answer each question before opening the suggested answer.

**1. After adding `trim_messages`, a chatbot no longer recalls an order number the user gave at the start of the conversation. What are your options?**

<details>
<summary>Show answer</summary>

Trimming saves tokens by dropping older turns. Keep the order number as a separate structured state field, summarize older turns while retaining recent ones, or save important facts to long-term memory. Each option adds complexity, and summaries cost an extra model call and can lose details.

</details>

**2. A provider rejects a trimmed conversation because it begins with a tool result. Which trimming settings would you check?**

<details>
<summary>Show answer</summary>

Set `start_on="human"` so the retained window begins with a human message, use `allow_partial=False` to avoid cutting messages, and use `include_system=True` if the system instructions must remain. Check that each retained tool result still follows the assistant message that requested the tool.

</details>

**3. Two users chat with the same bot at the same time, and one sees details from the other's conversation. The app saves intermediate data on a node object's `self` attributes. Why?**

<details>
<summary>Show answer</summary>

The node object is shared across requests, so concurrent runs overwrite or read each other's data. Keep request data in graph state and give each conversation its own `thread_id`. In a multi-user service, also check that the authenticated user is allowed to use that thread.

</details>

**4. You are starting a new chatbot and find this guide's `RunnableWithMessageHistory` example. Which approach would you use?**

<details>
<summary>Show answer</summary>

`RunnableWithMessageHistory` is deprecated in the pinned LangChain version; keep it only to understand or maintain existing chains. For a new chatbot, use a LangGraph checkpointer with `thread_id`, for example through `create_agent(..., checkpointer=...)`. Use SQLite or PostgreSQL if conversations must survive restarts; `InMemorySaver` loses them.

</details>

**5. A graph receives untrusted JSON from an API. Would you make the whole graph state Pydantic, or use a TypedDict?**

<details>
<summary>Show answer</summary>

Use Pydantic where runtime validation matters, typically at the API boundary, because a TypedDict does not enforce its types at runtime. Internal graph state can remain a TypedDict to keep overhead low. Use Pydantic throughout if every update must satisfy a strict contract.

</details>

More practice: [Memory interview questions](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#memory) · [Query transforms and memory, Part H](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-h--bootcamp-query-transforms-retrieval-strategies-correctiveadaptive-rag-memory--state-schemas).
