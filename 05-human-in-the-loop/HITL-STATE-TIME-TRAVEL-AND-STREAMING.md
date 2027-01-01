# HITL State Inspection, Editing, Time Travel & Streaming Modes

> Synthesized from the bootcamp notebooks `1-Humanintheloop.ipynb` (Agentic AI bootcamp dump) and `1-streaming.ipynb`. These build on [05 — Human-in-the-Loop](README.md), which covers `interrupt()` and `Command(resume=...)`. The earlier, breakpoint-based HITL style and state history are covered here. The notebooks already use **Groq** (`ChatGroq(model="qwen-qwq-32b")`).

---

## 1. Breakpoint-Based HITL (`interrupt_before` / `interrupt_after`)

Before `interrupt()` existed, LangGraph paused graphs with **static breakpoints**. The snippet below is legacy: `MemorySaver` is the older alias of `InMemorySaver`, and `interrupt_before` is the older static breakpoint.

```python
graph = builder.compile(checkpointer=MemorySaver(), interrupt_before=["tools"])
```

The graph runs until it reaches the `tools` node, then stops and saves a checkpoint. Inspect it, optionally edit it, then resume by streaming `None` with the **same** `thread_id`:

| Step | Code | Meaning |
|------|------|---------|
| Run until pause | `graph.stream(initial_input, thread, stream_mode="values")` | Stops before `tools` |
| Inspect | `graph.get_state(thread)` | `state.next` shows which node runs next (e.g., `('tools',)`) |
| History | `list(graph.get_state_history(thread))` | Every checkpoint for this thread, newest first |
| Resume | `graph.stream(None, thread, stream_mode="values")` | `None` means "continue from the saved checkpoint" |

`interrupt()` is now preferred for dynamic, conditional pauses inside a node. Breakpoints are still useful for debugging and for "always stop here" review points.

---

## 2. Editing State with `update_state`

The notebook's **"Edit Human Feedback"** section changes the pending tool call before it executes:

```python
thread = {"configurable": {"thread_id": "1"}}
for event in graph.stream({"messages": HumanMessage(content="Multiply 2 and 3")}, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()

# Human edits the request while paused
graph.update_state(thread, {"messages": [HumanMessage(content="No, please multiply 15 and 6")]})

for event in graph.stream(None, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()
```

Because `messages` uses the `add_messages` reducer, the update is **appended** rather than replacing history. The model then sees the correction.

### Waiting for user input with `as_node`

The third section adds a no-op `human_feedback` node and writes the human's reply **as if that node produced it**:

```python
def human_feedback(state: MessagesState):
    pass

user_input = input("Tell me how you want to update the state:")
graph.update_state(thread, {"messages": user_input}, as_node="human_feedback")
for event in graph.stream(None, thread, stream_mode="values"):
    event["messages"][-1].pretty_print()
```

`as_node` tells LangGraph which node's outgoing edges to follow next, so the graph continues along the intended path. Without it, LangGraph infers the node from the last writer, which can route incorrectly.

---

## 3. Time Travel

`get_state_history(thread)` returns all checkpoints. Pick an earlier one by its `checkpoint_id` and resume from there, optionally after `update_state`, to explore an alternative path:

```mermaid
flowchart LR
    S0["Checkpoint 0<br/>user: Multiply 2 and 3"] --> S1["Checkpoint 1<br/>assistant proposes tool call"]
    S1 -- "interrupt_before tools" --> P{"Human review"}
    P -- "approve" --> S2["tools executes"] --> S3["assistant answers"]
    P -- "edit via update_state" --> S1b["new checkpoint<br/>with correction"] --> S2
    S3 -. "get_state_history → replay from checkpoint 1" .-> S1
```

**Uses:** debugging a bad step, "what if the user had said X?", re-running from before a failed tool call, and audit trails.

**Pitfalls:**
- Replaying a checkpoint **re-executes** later nodes, including side-effecting tools. Make tools idempotent or gate them behind approval.
- Time travel needs a persistent checkpointer (`SqliteSaver` / Postgres) to survive restarts. `MemorySaver` loses history when the process ends.

---

## 4. Streaming Modes (`1-streaming.ipynb`)

The notebook builds a one-node chatbot (`SuperBot`) with `MemorySaver` and a `thread_id`, then compares streaming methods:

| Mode / method | Emits | Use for |
|---------------|-------|---------|
| `graph.stream(input, config)` (sync) | Per-step output (default `updates`: only what each node wrote) | Simple progress logs |
| `stream_mode="values"` | The **full state** after each node | Inspecting the whole conversation as it evolves |
| `stream_mode="updates"` | Only the state **delta** from each node | Seeing which node changed what |
| `stream_mode="messages"` | LLM **tokens** plus metadata | Chat UIs that type out answers |
| `graph.astream(...)` | Async version of `stream` | Async servers (FastAPI) |
| `graph.astream_events(..., version="v2")` | Fine-grained events (`on_chat_model_stream`, `on_tool_start`, ...) | Token streaming plus tool/chain lifecycle events |

```python
config = {"configurable": {"thread_id": "3"}}
for chunk in graph_builder.stream({"messages": "I also like football"}, config, stream_mode="values"):
    print(chunk)

async for event in graph_builder.astream_events({"messages": ["Hi"]}, config, version="v2"):
    if event["event"] == "on_chat_model_stream":
        print(event["data"]["chunk"].content, end="")
```

**Memory check:** because the graph is compiled with a checkpointer, the second turn (`"I also like football"`) on the same `thread_id` still remembers `"Hi, My name is Krish"`. A new `thread_id` starts a fresh conversation.

---

## Practice

1. Compile a tool-calling graph with `interrupt_before=["tools"]`, pause, print `get_state(thread).next`, and resume with `None`.
2. While paused, call `update_state` with a corrected request and confirm the tool runs with the new arguments.
3. List `get_state_history(thread)` and replay from an earlier checkpoint.
4. Stream the same run with `updates`, `values` and `messages`, and note the difference.

Checkpoint mechanics are verified offline in [`scripts/verify_bootcamp_round3.py`](../scripts/verify_bootcamp_round3.py).
