"""01 — State, nodes, edges, partial updates."""
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END

class State(BaseModel):
    text: str = ""
    result: str = ""

def upper(state: State):
    return {"result": state.text.upper()}  # partial update

g = StateGraph(State)
g.add_node("upper", upper)
g.add_edge(START, "upper")
g.add_edge("upper", END)
graph = g.compile()

if __name__ == "__main__":
    print(graph.invoke({"text": "hello"}))
