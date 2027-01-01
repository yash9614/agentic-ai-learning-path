"""
Parallel interrupts — resume by interrupt id.

When several nodes interrupt in the same step, the result contains
multiple Interrupt objects. Resume with a dict keyed by interrupt id.

Pattern from Telusko / LangGraph HITL material.

Run (offline, no API key):
  python 12_parallel_interrupts.py
"""

from typing import Annotated, TypedDict
import operator

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver


class State(TypedDict):
    results: Annotated[list[str], operator.add]


def review_a(state: State):
    decision = interrupt({"skill": "search", "question": "Allow search?"})
    return {"results": [f"search={decision}"]}


def review_b(state: State):
    decision = interrupt({"skill": "book", "question": "Allow booking?"})
    return {"results": [f"book={decision}"]}


def finish(state: State):
    return {"results": ["done"]}


builder = StateGraph(State)
builder.add_node("review_a", review_a)
builder.add_node("review_b", review_b)
builder.add_node("finish", finish)

# Both reviews run in parallel from START
builder.add_edge(START, "review_a")
builder.add_edge(START, "review_b")
builder.add_edge("review_a", "finish")
builder.add_edge("review_b", "finish")
builder.add_edge("finish", END)

graph = builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "parallel-demo"}}

    # First call pauses at both interrupts
    result = graph.invoke({"results": []}, config)
    pending = result.get("__interrupt__", [])
    print(f"Paused with {len(pending)} interrupts:")
    for item in pending:
        print(f"  id={item.id}  value={item.value}")

    # Resume each by its id
    replies = {item.id: "yes" for item in pending}
    final = graph.invoke(Command(resume=replies), config)
    print("\nFinal results:", final["results"])
