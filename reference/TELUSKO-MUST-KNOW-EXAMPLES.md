# Telusko Must-Know Concepts & Code Examples

Practical patterns extracted from the Telusko Agentic AI Engineering with Python materials.

Focus: what you should be able to write or explain in an interview.

---

## 1. Basic MCP Server

```python
from fastmcp import FastMCP

mcp = FastMCP("SupportTools")

@mcp.tool
def get_order_status(order_id: str) -> str:
    """Look up the status of an order by ID."""
    # In real code, query a database
    return f"Order {order_id} is shipped"

@mcp.tool
def create_refund_request(order_id: str, reason: str) -> str:
    """Create a refund request. Requires human approval in production."""
    return f"Refund requested for {order_id}: {reason}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

**Must know:** Tools are decorated functions. The docstring becomes the tool description the model sees. Use `stdio` for local agents or HTTP for remote.

---

## 2. LangGraph with Interrupt (HITL)

```python
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command
from typing import TypedDict

class State(TypedDict):
    request: str
    approved: bool

def ask_approval(state: State):
    decision = interrupt("Approve this action?")
    return {"approved": decision}

def execute(state: State):
    if state["approved"]:
        return {"request": state["request"] + " [executed]"}
    return {"request": state["request"] + " [rejected]"}

graph = StateGraph(State)
graph.add_node("approve", ask_approval)
graph.add_node("execute", execute)
graph.add_edge(START, "approve")
graph.add_edge("approve", "execute")
graph.add_edge("execute", END)

app = graph.compile(checkpointer=MemorySaver())

# First call pauses at interrupt
config = {"configurable": {"thread_id": "1"}}
app.invoke({"request": "refund 100"}, config)

# Later resume with human decision
app.invoke(Command(resume=True), config)
```

**Must know:** `interrupt()` pauses execution. A checkpointer is required. Resume with `Command(resume=...)`.

---

## 3. Reducer for Parallel Nodes

```python
from typing import Annotated
import operator

class State(TypedDict):
    docs: Annotated[list[str], operator.add]  # concatenates lists from parallel nodes

def retriever_a(state):
    return {"docs": ["doc from A"]}

def retriever_b(state):
    return {"docs": ["doc from B"]}

# After both run in parallel, state["docs"] == ["doc from A", "doc from B"]
```

**Must know:** Without a reducer, the last write wins. `operator.add` (or a custom function) merges parallel updates.

---

## 4. Send for Map-Reduce

```python
from langgraph.types import Send

def fan_out(state):
    # Dynamically send work to multiple workers
    return [Send("worker", {"item": item}) for item in state["items"]]

def worker(state):
    return {"results": [process(state["item"])]}

# Add a reducer on "results" to collect all worker outputs
```

**Must know:** `Send` enables dynamic fan-out. Pair it with a reducer to collect results.

---

## 5. Simple Tool-Calling Agent Pattern

```python
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

@tool
def search_policy(query: str) -> str:
    """Search internal policy documents."""
    return "Policy: returns accepted within 30 days."

agent = create_react_agent(model, tools=[search_policy])
result = agent.invoke({"messages": [("user", "Can I return this?")]})
```

**Must know:** The tool docstring is critical. The model decides when to call it based on the description.

---

## Must-Know Concepts Checklist

- [ ] MCP: tools are decorated functions; client does `list_tools` then `call_tool`
- [ ] `interrupt()` + checkpointer + `Command(resume=...)` for HITL
- [ ] Reducers merge parallel state updates
- [ ] `Send` for dynamic map-reduce
- [ ] Durable checkpointer (SQLite/Postgres) for production HITL
- [ ] Max iterations / recursion limit to prevent loops
- [ ] Least-privilege tools + human approval for side effects
- [ ] Structured outputs (Pydantic) over free-text parsing

---

*These patterns appear throughout the Telusko LangGraph, MCP, and agent sessions. Being able to sketch or write them is high-value in interviews.*
