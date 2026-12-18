# LangGraph Core Patterns — Worked Reference

> Practical patterns to raise LangGraph coverage.  
> Use with the Telusko foundations guide and the external notebooks.

---

## 1. Basic StateGraph

```python
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END

class State(BaseModel):
    query: str
    answer: str = ""

def respond(state: State):
    return {"answer": f"Processed: {state.query}"}

g = StateGraph(State)
g.add_node("respond", respond)
g.add_edge(START, "respond")
g.add_edge("respond", END)
graph = g.compile()
```

## 2. Conditional Routing

```python
from typing import Literal

def route(state: State) -> Literal["billing", "technical", "general"]:
    q = state.query.lower()
    if "bill" in q or "payment" in q:
        return "billing"
    if "error" in q or "bug" in q:
        return "technical"
    return "general"

g.add_conditional_edges("classify", route)
```

## 3. Parallel + Reducer

```python
import operator
from typing import Annotated

class State(BaseModel):
    facts: Annotated[list[str], operator.add] = []

def places(state): return {"facts": ["place info"]}
def food(state): return {"facts": ["food info"]}
# multiple edges from START; join node sees the combined list
```

## 4. Custom Reducer

```python
def keep_highest(current: int, new: int) -> int:
    return max(current or 0, new)

class State(BaseModel):
    score: Annotated[int, keep_highest] = 0
```

## 5. Tool-Calling Loop

```python
from langgraph.prebuilt import ToolNode, tools_condition

g.add_node("agent", call_model)
g.add_node("tools", ToolNode(tools))
g.add_conditional_edges("agent", tools_condition)
g.add_edge("tools", "agent")
```

## 6. Durable HITL

```python
from langgraph.types import interrupt, Command
from langgraph.checkpoint.sqlite import SqliteSaver

def ask(state):
    decision = interrupt("Approve? (yes/no)")
    return {"decision": decision}

with SqliteSaver.from_conn_string("checkpoints.db") as cp:
    graph = g.compile(checkpointer=cp)
    config = {"configurable": {"thread_id": "t1"}}
    graph.invoke(input, config)          # pauses
    graph.invoke(Command(resume="yes"), config)  # resumes
```

## 7. Send Map-Reduce

```python
from langgraph.types import Send

def fan_out(state):
    return [Send("worker", {"item": i}) for i in state.items]

g.add_conditional_edges(START, fan_out, ["worker"])
```

## 8. Command for Dynamic Goto

```python
from langgraph.types import Command

def decide(state) -> Command:
    if state.score > 8:
        return Command(update={"status": "done"}, goto=END)
    return Command(update={"status": "retry"}, goto="generate")
```

---

## Checklist
- [ ] Sequential graph
- [ ] Conditional router
- [ ] Parallel + reducer
- [ ] Custom reducer
- [ ] Tool loop
- [ ] HITL with SQLite that survives restart
- [ ] Send fan-out
- [ ] Command-based routing

Related: [LANGGRAPH-FOUNDATIONS-TO-HITL.md](LANGGRAPH-FOUNDATIONS-TO-HITL.md)
