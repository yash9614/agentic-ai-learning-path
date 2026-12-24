# LangGraph Mechanics: Parallel + Reducers, Send, Subgraphs, Command, Checkpointers & Streaming

> A consolidated, runnable reference for the LangGraph control-flow and persistence features, written against **LangGraph 1.3.6**. Every snippet below comes from [`examples/review-gaps/langgraph_mechanics.py`](../examples/review-gaps/langgraph_mechanics.py) (offline, no LLM) or [`examples/review-gaps/langgraph_postgres_checkpointer.py`](../examples/review-gaps/langgraph_postgres_checkpointer.py) (needs Postgres). It fills the gaps between the short scripts in [examples/](examples/) and the HITL guide.

Related: [LangGraph Foundations → HITL](LANGGRAPH-FOUNDATIONS-TO-HITL.md) · [State, Routing & Checkpointing](STATE-ROUTING-CHECKPOINTING.md) · [HITL State, Time Travel & Streaming](../05-human-in-the-loop/HITL-STATE-TIME-TRAVEL-AND-STREAMING.md) · [Conversation Memory & State Schemas](CONVERSATION-MEMORY-AND-STATE-SCHEMAS.md)

---

## 1. Parallel fan-out with a reducer

When two nodes run in the same step and both write the same key, LangGraph needs a **reducer** to merge the writes. Without one it raises an error about concurrent updates.

```python
import operator
from typing import Annotated, TypedDict

class ResearchState(TypedDict, total=False):
    topic: str
    findings: Annotated[list[str], operator.add]   # reducer merges parallel writes

def search_docs(state): return {"findings": [f"docs about {state['topic']}"]}
def search_web(state):  return {"findings": [f"web results about {state['topic']}"]}
```

```mermaid
flowchart LR
    S([START]) --> A[start_research]
    A --> D[search_docs]
    A --> W[search_web]
    D --> J[summarize]
    W --> J
    J --> E([END])
```

Verified output: `['docs about LangGraph', 'web results about LangGraph', 'summary of 2 findings']`. The join node `summarize` runs only after both branches finish.

**Rule:** any key written by parallel branches (including `Send` workers) must be `Annotated[..., reducer]`. Keys written by only one branch per step do not need one.

## 2. `Send`: dynamic map-reduce

Static fan-out (section 1) has a fixed number of branches. `Send` creates a **dynamic** number of parallel tasks at run time, one per item.

```python
from langgraph.types import Send

class MapState(TypedDict, total=False):
    items: list[str]
    results: Annotated[list[str], operator.add]

def fan_out(state: MapState):
    return [Send("worker", {"item": i}) for i in state["items"]]

def worker(state: WorkerState):
    return {"results": [state["item"].upper()]}

g.add_node("worker", worker)
g.add_conditional_edges(START, fan_out, ["worker"])
g.add_edge("worker", END)
```

Each `Send("worker", payload)` runs `worker` with `payload` as its state. Results are merged by the `results` reducer. Verified output for `["a", "b", "c"]`: `['A', 'B', 'C']`.

Use `Send` for orchestrator-worker patterns: split a question into sub-questions, process documents in parallel, or run one evaluator per candidate.

## 3. Subgraphs

A compiled graph can be added as a node of another graph. If parent and subgraph share state keys, the subgraph reads and writes them directly.

```python
sub = StateGraph(SubState)
sub.add_node("count_words", count_words)
sub.add_edge(START, "count_words")
sub.add_edge("count_words", END)

parent = StateGraph(ParentState)
parent.add_node("analyze", sub.compile())   # compiled subgraph as a node
parent.add_node("label", label)
```

Verified output: `{'text': 'one two three four five six', 'words': 6, 'label': 'long'}`.

If the schemas differ, wrap the subgraph in a node function that maps parent state to subgraph input and back (see [examples/10_subgraph_invoke.py](examples/10_subgraph_invoke.py)). Subgraphs keep large graphs readable and let teams own separate pieces; with checkpointers, subgraphs can keep their own checkpoint namespace.

## 4. `Command(goto=...)`: update and route in one return

A node can return a `Command` that both updates state and chooses the next node, instead of splitting that logic between the node and a conditional edge.

```python
from langgraph.types import Command

def evaluate(state: RouteState) -> Command:
    attempts = state.get("attempts", 0) + 1
    if state["score"] >= 8 or attempts >= 3:
        return Command(update={"attempts": attempts, "status": "done"}, goto="finish")
    return Command(update={"attempts": attempts, "score": state["score"] + 3}, goto="evaluate")

g.add_node("evaluate", evaluate, destinations=("evaluate", "finish"))
```

Verified output from `{"score": 2}`: `{'score': 8, 'attempts': 3, 'status': 'done'}`. The `attempts >= 3` guard bounds the loop. `destinations` tells the graph renderer which edges are possible. `Command` is also how you resume interrupts (`Command(resume=...)`) and how a tool can update state.

## 5. `interrupt()` / `Command(resume=...)` with a durable checkpointer

```python
def ask(state):
    answer = interrupt({"approve?": state["action"]})   # pauses here
    return {"approved": str(answer).lower() == "yes"}

graph = builder.compile(checkpointer=saver)
config = {"configurable": {"thread_id": "approval-1"}}
paused = graph.invoke({"action": "send email"}, config)  # returns "__interrupt__"
done = graph.invoke(Command(resume="yes"), config)       # same thread_id resumes
```

A checkpointer is required: it stores the paused state under the `thread_id`. See also [`examples/production-patterns/langgraph_hitl_approval.py`](../examples/production-patterns/langgraph_hitl_approval.py).

## 6. Checkpointers: in-memory, SQLite, Postgres

| Checkpointer | Package | Use |
|--------------|---------|-----|
| `InMemorySaver` | `langgraph` | Tests, demos; lost on restart |
| `SqliteSaver` | `langgraph-checkpoint-sqlite` | Local development, single process |
| `PostgresSaver` / `AsyncPostgresSaver` | `langgraph-checkpoint-postgres` | Production, multiple workers |

SQLite, re-opening the same file after a simulated restart:

```python
from langgraph.checkpoint.sqlite import SqliteSaver

with SqliteSaver.from_conn_string("checkpoints.sqlite") as saver:
    hitl = build_hitl(saver)
    print(hitl.get_state(config).next)          # ('ask',)  still paused
    done = hitl.invoke(Command(resume="yes"), config)
```

Postgres:

```python
from langgraph.checkpoint.postgres import PostgresSaver

with PostgresSaver.from_conn_string(DB_URI) as saver:
    saver.setup()                               # creates checkpoint tables once
    graph = builder.compile(checkpointer=saver)
    graph.invoke({"request": "refund order 7"}, config)
# later, in another process:
with PostgresSaver.from_conn_string(DB_URI) as saver:
    graph = builder.compile(checkpointer=saver)
    graph.invoke(Command(resume="yes"), config)
```

Verified against a local PostgreSQL 17: the paused thread was resumed from a new connection, and `setup()` created `checkpoints`, `checkpoint_blobs`, `checkpoint_writes` and `checkpoint_migrations`. In async servers use `AsyncPostgresSaver` with `await graph.ainvoke(...)`.

`thread_id` identifies a conversation/run, not necessarily a user: one user can have many threads.

## 7. Streaming: sync and async

| Mode | Yields |
|------|--------|
| `values` | Full state after each step |
| `updates` | Only each node's output |
| `messages` | LLM tokens plus metadata (for chat UIs) |
| `custom` | Data written by nodes through a stream writer |
| `debug` | Detailed events |

```python
for chunk in graph.stream({"topic": "streaming"}, stream_mode="updates"):
    print(chunk)

# Several modes at once: each item is a (mode, chunk) tuple
for mode, chunk in graph.stream({"topic": "multi"}, stream_mode=["updates", "values"]):
    print(mode, chunk)

# Async (FastAPI / async agents)
async for mode, chunk in graph.astream(payload, stream_mode=["updates", "values"]):
    print(mode, chunk)
```

Verified: sync `updates` printed one dict per node; `astream` with two modes yielded `(mode, chunk)` tuples. Use `subgraphs=True` to also receive events from subgraphs.

## 8. Key takeaways

- Parallel writes to one key need a reducer.
- `Send` = dynamic fan-out; reducers collect the results.
- Subgraphs compose graphs; share keys or map state explicitly.
- `Command` updates state and routes (and resumes interrupts).
- Interrupts and memory need a checkpointer; use Postgres in production.
- Choose stream modes by consumer: UI tokens (`messages`), debugging (`updates`, `debug`).

## 9. Common mistakes

- Parallel branches writing a list key without a reducer.
- Returning `Send` objects from a plain edge instead of a conditional edge.
- Calling `interrupt()` without a checkpointer.
- Resuming with a different `thread_id`.
- Using `InMemorySaver` for approvals that must survive restarts.
- Forgetting `saver.setup()` on a new Postgres database.
