"""06 — interrupt() requires a checkpointer."""
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

class State(BaseModel):
    approved: str = ""

def ask(state: State):
    decision = interrupt("Approve? yes/no")
    return {"approved": decision}

g = StateGraph(State)
g.add_node("ask", ask)
g.add_edge(START, "ask")
g.add_edge("ask", END)
graph = g.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "demo"}}
    graph.invoke({}, config)  # pauses
    print(graph.invoke(Command(resume="yes"), config))
