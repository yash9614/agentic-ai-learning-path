# LangGraph State, Routing & Checkpointing — Worked Examples

> Source material: `full-stack-ai-with-python/langraph_learn/` (`chat.py`, `chat_2.py`, `chat_checkpoint.py`, `docker-compose.yml`) from [Nrish_Karik_SataDience](https://github.com/yash9614/Nrish_Karik_SataDience/tree/main/full-stack-ai-with-python).

Three small scripts show the three ideas every agent graph builds on: **shared message state**, **conditional routing**, and **persistent checkpoints per thread**.

## 1. Message state with the `add_messages` reducer (`chat.py`)

```python
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

class State(TypedDict):
    messages: Annotated[list, add_messages]

def chatbot(state: State):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}      # return only the update

def samplenode(state: State):
    return {"messages": ["Sample Message Appended"]}

builder = StateGraph(State)
builder.add_node("chatbot", chatbot)
builder.add_node("samplenode", samplenode)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", "samplenode")
builder.add_edge("samplenode", END)
graph = builder.compile()
```

Key points:

- `Annotated[list, add_messages]` tells LangGraph to **append** new messages (and update messages with the same id) instead of replacing the list.
- Nodes return **partial updates**; the reducer merges them into state.
- Without a reducer, a node returning `{"messages": [new]}` would overwrite the conversation.
- Plain strings in the messages list are converted to human messages.

```mermaid
flowchart LR
    S((START)) --> C[chatbot<br/>LLM reply appended]
    C --> N[samplenode<br/>sample message appended]
    N --> E((END))
```

## 2. Conditional edges for evaluation / fallback (`chat_2.py`)

State holds custom fields instead of messages:

```python
from typing import Literal, Optional

class State(TypedDict):
    user_query: str
    llm_output: Optional[str]
    is_good: Optional[bool]

def evaluate_response(state: State) -> Literal["chatbot_gemini", "endnode"]:
    if state.get("is_good"):
        return "endnode"
    return "chatbot_gemini"

builder.add_conditional_edges("chatbot", evaluate_response)
```

```mermaid
flowchart LR
    S((START)) --> A[chatbot<br/>first model]
    A --> Q{evaluate_response}
    Q -->|good| END1[endnode]
    Q -->|not good| B[chatbot_gemini<br/>fallback model]
    B --> END1
    END1 --> E((END))
```

Lessons:

- A conditional edge function **returns the name of the next node**. The return type annotation documents the possible routes.
- The reference hardcodes `if False:` so it **always** routes to the fallback. A real evaluator sets `is_good` (rules, a judge model, or validation) and the router reads it.
- The node named `chatbot_gemini` actually calls an OpenAI model in the reference — name nodes after their role, not a vendor.
- Nodes in the reference **mutate `state`** and return it. Prefer returning a new partial update dict; mutation can cause subtle bugs with parallel branches or checkpointed state.
- This is the evaluator-optimizer / fallback pattern in miniature. Add a retry counter if the fallback can loop back.

## 3. Checkpointing with MongoDB and `thread_id` (`chat_checkpoint.py`)

```python
from langgraph.checkpoint.mongodb import MongoDBSaver

DB_URI = "mongodb://localhost:27017"   # read credentials from environment in real apps

with MongoDBSaver.from_conn_string(DB_URI) as checkpointer:
    graph = builder.compile(checkpointer=checkpointer)
    config = {"configurable": {"thread_id": "user-123"}}
    for chunk in graph.stream({"messages": ["what is my name?"]}, config, stream_mode="values"):
        chunk["messages"][-1].pretty_print()
```

- The checkpointer saves state after each step. On the next call with the **same `thread_id`**, earlier messages are loaded, so the bot remembers the conversation.
- A different `thread_id` starts a fresh conversation. The reference comment equates `thread_id` with `user_id`; in practice one user can have many threads (conversations), so keep them separate.
- `stream_mode="values"` yields the full state after each step; `"updates"` yields only node outputs; `"messages"` streams tokens.
- MongoDB runs locally via the reference `docker-compose.yml`. Other checkpointers: `InMemorySaver` (tests), `SqliteSaver`, Postgres.
- **Local dev credentials** in compose files (`admin/admin`) must never be reused in production.
- Close the checkpointer context when done (`with` block), as the reference does.

## 4. Short-term vs long-term memory

| | Short-term (thread) | Long-term (user) |
|--|--|--|
| Mechanism | Checkpointer + `thread_id` | Store / memory layer + `user_id` (e.g. LangGraph store, mem0) |
| Remembers | Messages and state of one conversation | Facts and preferences across conversations |
| Example | "What did I just ask?" | "Remember I prefer vegetarian food" |

See [Memory Agents, Voice Agents & Data Agents](../06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md).

## Practice

- [ ] Build the linear graph and print state after each node.
- [ ] Make the evaluator actually judge the answer and route accordingly, with a retry cap.
- [ ] Run two threads against MongoDB and confirm they do not share history.
- [ ] Compare `stream_mode="values"`, `"updates"` and `"messages"`.

## Interview Questions

1. What does `add_messages` do, and what happens without a reducer?
2. What does a conditional edge function return?
3. How does `thread_id` isolate conversations?
4. Why prefer returning updates over mutating state?
5. Which checkpointer would you use in development vs production?
