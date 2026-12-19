"""11 — Command and Send (patterns)."""
from langgraph.types import Command, Send

def decide(state) -> Command:
    if state.get("score", 0) > 8:
        return Command(update={"status": "done"}, goto="__end__")
    return Command(update={"status": "retry"}, goto="generate")

def fan_out(state):
    return [Send("worker", {"item": i}) for i in state.get("items", [])]

print("Command and Send pattern stubs ready.")
