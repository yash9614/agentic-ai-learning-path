"""05 — Custom reducer (keep highest)."""
from typing import Annotated
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END

def keep_highest(current: int, new: int) -> int:
    return max(current or 0, new)

class State(BaseModel):
    score: Annotated[int, keep_highest] = 0

def n1(state: State):
    return {"score": 80}

def n2(state: State):
    return {"score": 95}

g = StateGraph(State)
g.add_node("n1", n1)
g.add_node("n2", n2)
g.add_edge(START, "n1")
g.add_edge(START, "n2")
g.add_edge("n1", END)
g.add_edge("n2", END)
graph = g.compile()

if __name__ == "__main__":
    print(graph.invoke({}))
