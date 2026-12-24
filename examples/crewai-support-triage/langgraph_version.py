"""The same support-triage router built in LangGraph, for comparison with support_flow.py.

Same steps: classify the ticket, draft a reply (guardrail: never promise a refund,
retry up to 2 times), route refunds to a human reviewer, persist state in SQLite.
Classification and drafting use keyword rules / templates here, matching the
offline fake model used by the CrewAI version, so both run without API keys.
This version has no LLM path; it is deterministic.

  uv run langgraph_version.py
"""

from __future__ import annotations

import operator
import os
import sqlite3
from pathlib import Path
from typing import Annotated, Literal, TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from fake_llm import classify_keywords
from triage_crew.crew import PROMISES

HERE = Path(__file__).parent

REPLIES = {
    "refund": "Thanks for reaching out. I have passed your refund request to our billing team for review.",
    "billing": "Thanks for flagging this. Our billing team will check the charge on your account.",
    "technical": "Sorry for the trouble. Please try signing out and back in; our technical team is looking into it.",
    "general": "Thanks for your message. A support specialist will get back to you shortly.",
}


class TriageState(TypedDict, total=False):
    ticket: str
    category: str
    priority: str
    reply: str
    status: str
    reviewer_feedback: str
    history: Annotated[list[str], operator.add]


def receive(state: TriageState) -> dict:
    return {"status": "new", "history": ["received"]}


def classify(state: TriageState) -> dict:
    category, priority = classify_keywords(state["ticket"])
    return {"category": category, "priority": priority, "status": "classified", "history": [f"classified:{category}"]}


def draft(state: TriageState) -> dict:
    reply = REPLIES[state["category"]]
    for _ in range(3):  # guardrail with up to 2 retries
        if not PROMISES.search(reply) and len(reply.split()) <= 80:
            break
        reply = REPLIES[state["category"]]
    return {"reply": reply}


def route(state: TriageState) -> str:
    return "review" if state["category"] == "refund" else "send"


def send(state: TriageState) -> dict:
    return {"status": "sent", "history": ["sent"]}


def review(state: TriageState) -> dict:
    decision = interrupt({"question": "Approve this refund reply?", "reply": state["reply"]})
    return {"reviewer_feedback": decision, "history": ["awaiting_review"]}


def after_review(state: TriageState) -> str:
    return "approved" if state["reviewer_feedback"] == "approved" else "rejected"


def approved(state: TriageState) -> dict:
    return {"status": "refund_approved", "history": ["refund_approved"]}


def rejected(state: TriageState) -> dict:
    return {
        "status": "refund_rejected",
        "reply": "Your refund request needs a manual review. A billing specialist will contact you.",
        "history": ["refund_rejected"],
    }


def build_graph(checkpointer):
    g = StateGraph(TriageState)
    g.add_node("receive", receive)
    g.add_node("classify", classify)
    g.add_node("draft", draft)
    g.add_node("send", send)
    g.add_node("review", review)
    g.add_node("approved", approved)
    g.add_node("rejected", rejected)
    g.add_edge(START, "receive")
    g.add_edge("receive", "classify")
    g.add_edge("classify", "draft")
    g.add_conditional_edges("draft", route, {"review": "review", "send": "send"})
    g.add_conditional_edges("review", after_review, {"approved": "approved", "rejected": "rejected"})
    for node in ("send", "approved", "rejected"):
        g.add_edge(node, END)
    return g.compile(checkpointer=checkpointer)


def run(graph, ticket: str, thread_id: str, decision: str = "approved") -> dict:
    config = {"configurable": {"thread_id": thread_id}}
    result = graph.invoke({"ticket": ticket, "history": []}, config)
    if "__interrupt__" in result:
        result = graph.invoke(Command(resume=decision), config)
    return result


def main() -> None:
    db = os.getenv("LANGGRAPH_DB", str(HERE / "langgraph_triage.db"))
    conn = sqlite3.connect(db, check_same_thread=False)
    graph = build_graph(SqliteSaver(conn))
    for ticket, thread, decision in (
        ("I was charged twice, please send my invoice", "billing-1", "approved"),
        ("I want a refund for order A-1001", "refund-1", "rejected"),
    ):
        out = run(graph, ticket, thread, decision)
        print(f"{ticket!r} -> {out['category']} / {out['status']}: {out['reply']}")
        snapshot = graph.get_state({"configurable": {"thread_id": thread}})
        print("  checkpoint history:", snapshot.values.get("history"))


if __name__ == "__main__":
    main()
