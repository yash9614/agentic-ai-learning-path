"""Support-triage router as a CrewAI Flow.

  receive_ticket (@start)
      -> classify (runs the triage crew: classify + draft reply)
      -> route (@router)  -- billing / technical / general --> send_reply
                          -- refund -----------------------> review_refund (@human_feedback)
                                                               -- approved --> send_reply
                                                               -- rejected --> close_rejected

State is a Pydantic model. @persist saves it to SQLite after each step.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from crewai.flow.flow import Flow, listen, router, start
from crewai.flow.human_feedback import human_feedback


class ScriptedReviewer:
    """HumanFeedbackProvider that answers with a fixed string (demos and tests).

    Without a provider, @human_feedback asks on the console with input().
    """

    def __init__(self, answer: str | None = None):
        self.answer = answer

    def request_feedback(self, context, flow) -> str:
        # Read at review time so tests and demos can choose the answer per run.
        return self.answer or flow.scripted_feedback or os.getenv("CREWAI_REVIEWER_ANSWER", "approved")
from crewai.flow.persistence import persist
from crewai.flow.persistence.sqlite import SQLiteFlowPersistence
from crewai.flow.persistence.base import FlowPersistence
from pydantic import BaseModel

from fake_llm import FakeLLM
from triage_crew.crew import TriageCrew

HERE = Path(__file__).parent


def default_persistence() -> SQLiteFlowPersistence:
    return SQLiteFlowPersistence(os.getenv("CREWAI_FLOW_DB", str(HERE / "support_flows.db")))


class TriageState(BaseModel):
    id: str = ""  # required by @persist
    ticket: str = ""
    category: str = ""
    priority: str = ""
    reply: str = ""
    status: Literal["new", "classified", "sent", "refund_approved", "refund_rejected"] = "new"
    reviewer_feedback: str = ""
    history: list[str] = []


def pick_llm(fake_mode: str = "normal"):
    """Groq (open-weight) when GROQ_API_KEY is set; otherwise the deterministic fake model."""
    if os.getenv("GROQ_API_KEY"):
        from crewai import LLM

        return LLM(model=os.getenv("CREWAI_MODEL", "groq/llama-3.3-70b-versatile"), temperature=0)
    return FakeLLM(fake_mode)


@persist()
class SupportTriageFlow(Flow[TriageState]):
    fake_mode = "normal"
    scripted_feedback: str | None = "approved"  # tests pass a fixed answer; None asks on the console

    def __init__(self, persistence: FlowPersistence | None = None, fake_mode: str = "normal", scripted_feedback: str | None = "approved", **kwargs):
        super().__init__(persistence=persistence or default_persistence(), **kwargs)
        self.fake_mode = fake_mode
        self.scripted_feedback = scripted_feedback

    @start()
    def receive_ticket(self):
        self.state.history.append("received")
        return self.state.ticket

    @listen(receive_ticket)
    def classify(self, ticket: str):
        crew = TriageCrew(pick_llm(self.fake_mode)).crew()
        crew.kickoff(inputs={"ticket": ticket})
        classification = crew.tasks[0].output.pydantic
        reply = crew.tasks[1].output.pydantic
        self.state.category = classification.category
        self.state.priority = classification.priority
        self.state.reply = reply.reply
        self.state.status = "classified"
        self.state.history.append(f"classified:{classification.category}")

    @router(classify)
    def route(self):
        return "refund" if self.state.category == "refund" else "auto_reply"

    @listen("auto_reply")
    def send_reply(self):
        self.state.status = "sent"
        self.state.history.append("sent")
        return self.state.reply

    @listen("refund")
    @human_feedback(
        message="Approve this refund reply? (approved/rejected)",
        emit=["approved", "rejected"],
        default_outcome="rejected",
        provider=None if os.getenv("CREWAI_INTERACTIVE_REVIEW") == "1" else ScriptedReviewer(),
    )
    def review_refund(self):
        self.state.history.append("awaiting_review")
        return self.state.reply

    @listen("approved")
    def refund_approved(self, result):
        self.state.status = "refund_approved"
        self.state.reviewer_feedback = getattr(result, "feedback", "") or ""
        self.state.history.append("refund_approved")
        return self.state.reply

    @listen("rejected")
    def close_rejected(self, result):
        self.state.status = "refund_rejected"
        self.state.reviewer_feedback = getattr(result, "feedback", "") or ""
        self.state.reply = "Your refund request needs a manual review. A billing specialist will contact you."
        self.state.history.append("refund_rejected")
        return self.state.reply


def history_rows(persistence, flow_id: str) -> int:
    return len(persistence.list_state_history(flow_id))


def report_usage(flow: SupportTriageFlow) -> None:
    """Flow.usage_metrics sums token usage of the latest kickoff, nested crews included."""
    usage = flow.usage_metrics
    if usage is None or usage.total_tokens == 0:
        print("  usage: no tokens recorded (offline fake model reports none; run with GROQ_API_KEY for real counts)")
        return
    # Rough Groq llama-3.3-70b-versatile list price, for illustration only.
    cost = usage.prompt_tokens / 1e6 * 0.59 + usage.completion_tokens / 1e6 * 0.79
    print(f"  usage: {usage.total_tokens} tokens ({usage.prompt_tokens} in, {usage.completion_tokens} out), ~${cost:.5f}")


def main() -> None:
    persistence = default_persistence()
    model = "Groq" if os.getenv("GROQ_API_KEY") else "offline fake model"
    print(f"model: {model}")

    for ticket, answer in (
        ("I was charged twice, please send my invoice", "approved"),
        ("I want a refund for order A-1001", "rejected"),
    ):
        flow = SupportTriageFlow(persistence=persistence, scripted_feedback=answer)
        flow.kickoff(inputs={"ticket": ticket})
        print(f"{ticket!r} -> {flow.state.category}/{flow.state.priority} / {flow.state.status}")
        print(f"  id {flow.state.id[:8]} history {flow.state.history}")
        report_usage(flow)

    # New run of a refund ticket that waits for review, used as the source below.
    source = SupportTriageFlow(persistence=persistence, scripted_feedback="rejected")
    source.kickoff(inputs={"ticket": "I want a refund for order A-1002"})
    src_id = source.state.id
    rows_before = history_rows(persistence, src_id)
    print(f"\nsource flow {src_id[:8]}: {source.state.status}, {rows_before} saved snapshots")

    # Resume: pass the existing id. Loads the latest snapshot, re-runs from @start,
    # keeps writing under the same id, so the source history grows.
    resumed = SupportTriageFlow(persistence=persistence, scripted_feedback="approved")
    resumed.kickoff(inputs={"id": src_id})
    print(f"resume with id: same id = {resumed.state.id == src_id}, status {resumed.state.status}, "
          f"snapshots {rows_before} -> {history_rows(persistence, src_id)}")

    # Fork: restore_from_state_id hydrates from the source's latest snapshot but
    # assigns a new state id. The source history stays as it was.
    rows_before = history_rows(persistence, src_id)
    fork = SupportTriageFlow(persistence=persistence, scripted_feedback="approved")
    fork.kickoff(restore_from_state_id=src_id)
    print(f"fork with restore_from_state_id: new id = {fork.state.id != src_id}, status {fork.state.status}, "
          f"source snapshots {rows_before} -> {history_rows(persistence, src_id)}, fork snapshots {history_rows(persistence, fork.state.id)}")


if __name__ == "__main__":
    main()
