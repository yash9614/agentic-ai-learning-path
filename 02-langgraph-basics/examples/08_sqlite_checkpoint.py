"""08 — Durable SQLite checkpoint (survives restart)."""
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

class State(BaseModel):
    step: int = 0

def inc(state: State):
    return {"step": state.step + 1}

g = StateGraph(State)
g.add_node("inc", inc)
g.add_edge(START, "inc")
g.add_edge("inc", END)

if __name__ == "__main__":
    with SqliteSaver.from_conn_string("checkpoints.db") as cp:
        graph = g.compile(checkpointer=cp)
        config = {"configurable": {"thread_id": "t1"}}
        print(graph.invoke({"step": 0}, config))
        print("Saved. Re-open the same db + thread_id to resume.")
