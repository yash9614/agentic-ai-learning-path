"""
HITL approval with durable SQLite checkpointer.

Classic Telusko pattern:
- interrupt() inside a node
- SqliteSaver so the pause survives process restart
- Command(resume=...) to continue
- Side effect happens *after* the interrupt

Run:
  python 14_hitl_sqlite.py
"""

from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.sqlite import SqliteSaver


class State(TypedDict):
    request: str
    approved: bool
    result: str


def receive(state: State):
    return {"result": f"received: {state['request']}"}


def human_gate(state: State):
    # Pauses here until resumed
    decision = interrupt({"approve": state["request"]})
    approved = str(decision).lower() in ("yes", "y", "approve")
    return {"approved": approved}


def execute(state: State):
    if state.get("approved"):
        return {"result": "executed side effect"}
    return {"result": "cancelled — no side effect"}


builder = StateGraph(State)
builder.add_node("receive", receive)
builder.add_node("human_gate", human_gate)
builder.add_node("execute", execute)
builder.add_edge(START, "receive")
builder.add_edge("receive", "human_gate")
builder.add_edge("human_gate", "execute")
builder.add_edge("execute", END)


if __name__ == "__main__":
    with SqliteSaver.from_conn_string("hitl_checkpoints.db") as checkpointer:
        graph = builder.compile(checkpointer=checkpointer)
        config = {"configurable": {"thread_id": "ticket-42"}}

        # First invoke — pauses at human_gate
        paused = graph.invoke({"request": "refund order 1001", "approved": False, "result": ""}, config)
        print("Paused. Interrupt payload:", paused.get("__interrupt__"))

        # In a real app you would exit here, then later resume the same thread.
        # For the demo we resume immediately.
        final = graph.invoke(Command(resume="yes"), config)
        print("After resume:", final)
