# LangGraph Advanced Patterns — Expanded

> Builds on the core worked patterns. Sources: Telusko notes (Parts 21–28), sourangshupal tutorials, d-hackmt.

---

## 1. Parallel Interrupts (resume by id)

```python
# Two nodes interrupt in the same step
pending = result["__interrupt__"]
replies = {item.id: "yes" for item in pending}
graph.invoke(Command(resume=replies), config)
```

## 2. Subgraph Isolation

```python
# Strong isolation
result = grade_subgraph.invoke({"marks": state.score})
return {"grade": result["grade"]}

# Or attach
graph.add_node("grade", grade_subgraph)
```

## 3. Graph as a Tool

```python
@tool
def plan_trip(interest: str) -> str:
    final = trip_graph.invoke({"interest": interest})
    return final["itinerary"]
```

## 4. Dynamic Nodes at Runtime

```python
def build(steps: list[str]):
    g = StateGraph(State)
    prev = START
    for name in steps:
        g.add_node(name, make_node(name))
        g.add_edge(prev, name)
        prev = name
    g.add_edge(prev, END)
    return g.compile()
```

## 5. Streaming for UIs

```python
for chunk in graph.stream(input, config, stream_mode=["updates", "messages"]):
    mode, data = chunk
    if mode == "messages":
        token, meta = data
        # yield token
```

## 6. Recursion Safety

```python
from langgraph.errors import GraphRecursionError
try:
    graph.invoke(...)
except GraphRecursionError:
    # handle loop
```

## Project 1 / 2 Mapping
- Routing → ticket category
- Corrective loop → grade retrieval
- HITL + SQLite → Project 2
- Streaming → `/triage/stream`
- Subgraph → optional specialist step

Related: [LANGGRAPH-CORE-PATTERNS-WORKED.md](LANGGRAPH-CORE-PATTERNS-WORKED.md)
