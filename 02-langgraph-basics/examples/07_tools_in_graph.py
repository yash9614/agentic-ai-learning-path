"""07 — Tools inside a graph (ToolNode + tools_condition)."""
from typing import Annotated
from pydantic import BaseModel
from langchain_core.tools import tool
from langchain_core.messages import AnyMessage, HumanMessage
from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

@tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

class State(BaseModel):
    messages: Annotated[list[AnyMessage], add_messages] = []

def call_model(state: State):
    # Replace with a real model.bind_tools([add]) in practice
    return {"messages": []}

g = StateGraph(State)
g.add_node("agent", call_model)
g.add_node("tools", ToolNode([add]))
g.add_edge(START, "agent")
g.add_conditional_edges("agent", tools_condition)
g.add_edge("tools", "agent")
# graph = g.compile()  # uncomment when model is wired
print("Tool graph skeleton ready")
