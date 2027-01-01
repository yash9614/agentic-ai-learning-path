# 02 — LangGraph Basics

## Core Concepts

LangGraph models agent workflows as **state graphs**:

- **State**: Shared data (messages, intermediate results) that flows through the graph. One Pydantic model (or TypedDict) per graph.
- **Nodes**: Functions that do work (call LLM, call tool, update state). A node returns a partial update.
- **Edges**: Define the flow (normal or conditional).
- **Conditional edges**: Route based on state (e.g., if tool call needed, go to tools node).
- **Parallel nodes**: Multiple edges out of one node; join waits for all branches.
- **Loops**: Conditional edge pointing backwards, with a retry counter so it cannot run forever.

This is what enables cycles, branching, and persistent agent behavior.

## Advanced Concepts (Telusko + external tutorials)

- **Reducers**: When parallel nodes write the same field, use `Annotated[type, reducer]` (e.g. `operator.add` or custom function).
- **Subgraphs**: Attach one graph inside another (as a node or via `invoke`).
- **Memory & Checkpointers**: `InMemorySaver` or `SqliteSaver`. One checkpoint per step. Parent and subgraph can share or keep separate memory.
- **Commands**: `Command(update=..., goto=..., resume=...)` for control flow and resuming interrupts.
- **Send / Map-Reduce**: Fan-out work dynamically with `Send`.
- **Dynamic nodes & edges**: Create nodes or conditional edges at runtime.
- **Tools inside graphs**: Bind tools, use `ToolNode`, interrupt *inside* a tool for approval.
- **Long-term memory** and functional API patterns (see sourangshupal tutorials).
- **Workflow patterns**: prompt chaining, parallelization, routing, orchestrator-worker, evaluator-optimizer (see d-hackmt/langgraph-life).

## Key Source Materials

- Telusko course folders: `Getting Started with LangGraph 17-10-2026` through `Advance LangGraph (part - 2) 15-11-2026`
- Progressive tutorials: [sourangshupal/langraph-tutorials](https://github.com/sourangshupal/langraph-tutorials) (10 notebooks: intro → conditional routing → tools → persistence → HITL → parallel/subgraphs → production → Command/functional API/long-term memory → multi-agent → testing/observability)
- Hands-on notebooks + diagrams: [d-hackmt/langgraph-life](https://github.com/d-hackmt/langgraph-life) (basics, components, debugging/Studio, workflows, HITL, RAG, multimodal)
- Codebasics LangGraph crash course: `bode_casics_aigen/langgraph-crash-course-main/` (simple graph, condition, chatbot, tool call, agent, memory, LangSmith, HITL) — see [reference/BODE-CASICS-AIGEN-EXTRACT.md](../reference/BODE-CASICS-AIGEN-EXTRACT.md)
- Original dump notebooks: `1-simplegraph.ipynb`, state schema examples

## Interview Questions

1. Why use LangGraph instead of a simple LangChain chain?
2. What is a StateGraph? How does state flow?
3. Explain nodes vs edges. What is a conditional edge?
4. How do you handle cycles in LangGraph? Why a retry counter?
5. What happens when two parallel nodes write the same field? How do reducers work?
6. Difference between attaching a subgraph as a node vs calling it with invoke?
7. How does checkpointing enable human-in-the-loop and multi-day runs?
8. What is the difference between `Command(goto=...)` and a normal edge?
9. Name three common workflow patterns you can implement with LangGraph (chaining, parallel, orchestrator-worker).

## Must-Do

Build a graph with parallel nodes + a reducer, then add a subgraph with its own memory, and finally add one interrupt that survives a process restart (SqliteSaver). Compare with the progressive notebooks in the two tutorial repos above and the bode_casics crash course.

## New: Worked Examples from full-stack-ai-with-python

[STATE-ROUTING-CHECKPOINTING.md](STATE-ROUTING-CHECKPOINTING.md) — `add_messages` reducer and partial updates, conditional edges for evaluation/fallback routing (and why a hardcoded router is a bug), MongoDB checkpointing with `thread_id`, streaming modes, and short-term vs long-term memory.

## Bootcamp Round 4: Conversation Memory & State Schemas

- [CONVERSATION-MEMORY-AND-STATE-SCHEMAS.md](CONVERSATION-MEMORY-AND-STATE-SCHEMAS.md) — `RunnableWithMessageHistory` with `session_id`, managing history with `trim_messages`, RAG with persistent memory using `MemorySaver` and `thread_id`, and TypedDict vs dataclass vs Pydantic state schemas.

**Worked patterns:** [LANGGRAPH-CORE-PATTERNS-WORKED.md](LANGGRAPH-CORE-PATTERNS-WORKED.md)

## LangGraph Mechanics: Send, Subgraphs, Checkpointers & Streaming

- [LANGGRAPH-MECHANICS-SEND-SUBGRAPHS-CHECKPOINTS-STREAMING.md](LANGGRAPH-MECHANICS-SEND-SUBGRAPHS-CHECKPOINTS-STREAMING.md) — runnable, consolidated guide to parallel fan-out with reducers, `Send` map-reduce, subgraphs, `Command(goto=...)`, interrupts, SQLite/Postgres checkpointers and sync/async streaming. Examples: [examples/review-gaps/](../examples/review-gaps/README.md).

## Additional checkpointer examples
- [examples/12_parallel_interrupts.py](examples/12_parallel_interrupts.py)
- [examples/13_time_travel.py](examples/13_time_travel.py)

## Check Your Understanding

Answer each question before opening the suggested answer.

**1. Two parallel branches each return `{"findings": ["..."]}`. The graph fails with `InvalidUpdateError`. Later, every node starts appending to that same list and the context keeps growing. What do you do?**

<details>
<summary>Show answer</summary>

Declare a reducer such as `Annotated[list[str], operator.add]` so writes from the same step are merged. Without a reducer, concurrent writes to one key fail. An appending reducer grows on every write, so keep only the fields and amount of history you need, or use a custom reducer. See [LangGraph mechanics](LANGGRAPH-MECHANICS-SEND-SUBGRAPHS-CHECKPOINTS-STREAMING.md).

</details>

**2. One request processes three documents, another processes twenty, and the number is known only at runtime. Would you draw a fixed set of parallel edges?**

<details>
<summary>Show answer</summary>

Use a conditional edge that returns one `Send` per document to a registered worker node, and collect the worker outputs with a reducer. Fixed parallel edges are simpler when the branches are always the same. Limit concurrency if a large batch could hit model rate limits.

</details>

**3. A node returns `Command(goto="finish")`, but it also has a normal edge to `notify`. A developer expected only `finish` to run. What should they expect, and how do you keep routing readable?**

<details>
<summary>Show answer</summary>

Both paths run: a normal outgoing edge still applies alongside `Command(goto=...)`. Remove the extra normal edge if `Command` should fully control routing. Use `Command` when the node decides the next step while producing an update; use a separate conditional edge when you want the routing rule to be easy to find and test.

</details>

**4. A parent graph stores `ticket_text`, while a reusable subgraph expects `text`. Should the compiled subgraph be attached directly as a node?**

<details>
<summary>Show answer</summary>

Attach it directly when parent and subgraph share the relevant keys. Here, wrap the subgraph in a node function that maps `ticket_text` into `text` and maps the subgraph's output back to parent fields. The wrapper adds a little code but keeps the subgraph independent. See [subgraphs](LANGGRAPH-MECHANICS-SEND-SUBGRAPHS-CHECKPOINTS-STREAMING.md#3-subgraphs).

</details>

**5. A chat interface needs to show tokens as the model writes them, while a developer wants to see only what each node changed. Which streaming modes would you combine?**

<details>
<summary>Show answer</summary>

Pass `stream_mode=["messages", "updates"]`. The first yields LLM tokens with metadata and the second yields each node's updates. Use `values` only if you need the full state after every step, which sends more data.

</details>

More practice: [LangGraph interview questions](../08-projects-and-interview/INTERVIEW-QUESTIONS.md#langgraph-specific) · [Answered LangGraph questions](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#langgraph) · [Conversation memory checks](CONVERSATION-MEMORY-AND-STATE-SCHEMAS.md#check-your-understanding).
