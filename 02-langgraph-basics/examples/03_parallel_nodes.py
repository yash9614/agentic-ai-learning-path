"""03 — Parallel nodes."""
import operator
from typing import Annotated
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END

class State(BaseModel):
    facts: Annotated[list[str], operator.add] = []

def a(state: State):
    return {"facts": ["from-a"]}

def b(state: State):
    return {"facts": ["from-b"]}

def join(state: State):
    return {}

g = StateGraph(State)
g.add_node("a", a)
g.add_node("b", b)
g.add_node("join", join)
g.add_edge(START, "a")
g.add_edge(START, "b")
g.add_edge("a", "join")
g.add_edge("b", "join")
g.add_edge("join", END)
graph = g.compile()

if __name__ == "__main__":
    print(graph.invoke({}))
