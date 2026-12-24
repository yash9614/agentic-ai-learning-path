"""LangGraph human-in-the-loop: pause a refund approval with interrupt(), resume with Command.

Offline: no LLM is called. A checkpointer is required so the paused state survives
until a human responds, possibly much later.

Run:  python langgraph_hitl_approval.py
"""
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class RefundState(TypedDict, total=False):
    order_id: int
    amount: int
    eligible: bool
    decision: str
    status: str


def check_rules(state: RefundState) -> RefundState:
    # Deterministic eligibility (see refund_approval_service.py for the full rules).
    eligible = state["amount"] > 0 and state["order_id"] > 0
    return {"eligible": eligible}


def route_after_rules(state: RefundState) -> str:
    return "ask_human" if state["eligible"] else "reject_by_rules"


def reject_by_rules(state: RefundState) -> RefundState:
    return {"status": "REFUND_NOT_ELIGIBLE"}


def ask_human(state: RefundState) -> RefundState:
    # interrupt() pauses the graph and returns this payload to the caller.
    # On resume, interrupt() returns the value passed in Command(resume=...).
    answer = interrupt({
        "question": "Approve this refund?",
        "order_id": state["order_id"],
        "amount": state["amount"],
    })
    return {"decision": str(answer).strip().lower()}


def execute(state: RefundState) -> RefundState:
    if state["decision"] == "approve":
        return {"status": "REFUND_APPROVED"}
    return {"status": "REFUND_REJECTED"}


builder = StateGraph(RefundState)
builder.add_node("check_rules", check_rules)
builder.add_node("ask_human", ask_human)
builder.add_node("execute", execute)
builder.add_node("reject_by_rules", reject_by_rules)
builder.add_edge(START, "check_rules")
builder.add_conditional_edges("check_rules", route_after_rules,
                              {"ask_human": "ask_human", "reject_by_rules": "reject_by_rules"})
builder.add_edge("ask_human", "execute")
builder.add_edge("execute", END)
builder.add_edge("reject_by_rules", END)

graph = builder.compile(checkpointer=InMemorySaver())


def pending_interrupts(result: dict) -> list:
    return list(result.get("__interrupt__", []))


if __name__ == "__main__":
    for thread, decision in (("t-approve", "approve"), ("t-reject", "reject")):
        config = {"configurable": {"thread_id": thread}}
        paused = graph.invoke({"order_id": 1, "amount": 4999}, config)
        print(thread, "paused, waiting for:", [i.value for i in pending_interrupts(paused)])

        # Inspect the saved state while it waits (e.g. to show an approval queue).
        snapshot = graph.get_state(config)
        print(thread, "next node:", snapshot.next)

        done = graph.invoke(Command(resume=decision), config)
        print(thread, "final status:", done["status"])

    ruled_out = graph.invoke({"order_id": 1, "amount": 0}, {"configurable": {"thread_id": "t-rules"}})
    print("t-rules final status:", ruled_out["status"])
