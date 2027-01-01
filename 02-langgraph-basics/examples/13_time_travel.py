"""
Time travel + update_state — inspect history and replay from an earlier checkpoint.

Matches the HITL time-travel notes (get_state, get_state_history, update_state).

Run (offline):
  python 13_time_travel.py
"""

from typing import Annotated, TypedDict
import operator

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver


class State(TypedDict):
    step: int
    log: Annotated[list[str], operator.add]


def step_one(state: State):
    return {"step": 1, "log": ["step_one"]}


def step_two(state: State):
    return {"step": 2, "log": ["step_two"]}


def step_three(state: State):
    return {"step": 3, "log": ["step_three"]}


builder = StateGraph(State)
builder.add_node("step_one", step_one)
builder.add_node("step_two", step_two)
builder.add_node("step_three", step_three)
builder.add_edge(START, "step_one")
builder.add_edge("step_one", "step_two")
builder.add_edge("step_two", "step_three")
builder.add_edge("step_three", END)

graph = builder.compile(checkpointer=InMemorySaver())


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "time-travel-demo"}}

    # Run the full graph once
    final = graph.invoke({"step": 0, "log": []}, config)
    print("Final state:", final)

    # Inspect current state
    current = graph.get_state(config)
    print("\nCurrent next:", current.next)
    print("Current values:", current.values)

    # List history (newest first)
    print("\n--- Checkpoint history ---")
    history = list(graph.get_state_history(config))
    for i, snap in enumerate(history):
        print(f"  [{i}] step={snap.values.get('step')}  next={snap.next}  id={snap.config['configurable'].get('checkpoint_id', '')[:8]}")

    # Time travel: pick an earlier checkpoint (after step_one) and continue from there
    # history[0] is newest; pick one that still has work left
    earlier = None
    for snap in history:
        if snap.values.get("step") == 1 and snap.next:
            earlier = snap
            break

    if earlier:
        print("\nReplaying from checkpoint after step_one...")
        # Fork by updating state, then continue
        graph.update_state(earlier.config, {"log": ["edited-before-replay"]})
        resumed = graph.invoke(None, earlier.config)  # None = continue from this checkpoint
        print("Resumed result:", resumed)
    else:
        print("\nNo earlier checkpoint with pending work found (graph already finished).")
        print("Tip: use interrupt() or interrupt_before to create a pause you can travel from.")
