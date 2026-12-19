"""02 — Conditional edges."""
from typing import Literal
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END

class State(BaseModel):
    query: str
    route: str = ""

def classify(state: State) -> Literal["billing", "tech"]:
    return "billing" if "bill" in state.query.lower() else "tech"

def billing(state: State):
    return {"route": "billing"}

def tech(state: State):
    return {"route": "tech"}

g = StateGraph(State)
g.add_node("billing", billing)
g.add_node("tech", tech)
g.add_conditional_edges(START, classify)
g.add_edge("billing", END)
g.add_edge("tech", END)
graph = g.compile()

if __name__ == "__main__":
    print(graph.invoke({"query": "my bill is wrong"}))
