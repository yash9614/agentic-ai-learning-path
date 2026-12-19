"""10 — Subgraph via invoke (strong isolation)."""
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END

class GradeState(BaseModel):
    marks: int = 0
    grade: str = ""

def grade(state: GradeState):
    return {"grade": "Pass" if state.marks >= 40 else "Fail"}

sg = StateGraph(GradeState)
sg.add_node("grade", grade)
sg.add_edge(START, "grade")
sg.add_edge("grade", END)
grade_graph = sg.compile()

class Parent(BaseModel):
    marks: int = 0
    grade: str = ""

def call_sub(state: Parent):
    out = grade_graph.invoke({"marks": state.marks})
    return {"grade": out["grade"]}

g = StateGraph(Parent)
g.add_node("call_sub", call_sub)
g.add_edge(START, "call_sub")
g.add_edge("call_sub", END)
graph = g.compile()

if __name__ == "__main__":
    print(graph.invoke({"marks": 33}))
