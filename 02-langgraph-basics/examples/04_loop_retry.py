"""04 — Loop with retry counter."""
from typing import Literal
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END

class State(BaseModel):
    tries: int = 0
    done: bool = False

def work(state: State):
    tries = state.tries + 1
    return {"tries": tries, "done": tries >= 3}

def route(state: State) -> Literal["work", "end"]:
    return "end" if state.done else "work"

g = StateGraph(State)
g.add_node("work", work)
g.add_edge(START, "work")
g.add_conditional_edges("work", route, {"work": "work", "end": END})
graph = g.compile()

if __name__ == "__main__":
    print(graph.invoke({}))
