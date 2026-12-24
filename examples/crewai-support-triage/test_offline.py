"""Offline checks for the CrewAI support-triage demo and the LangGraph comparison.

No API key needed: the crew runs on fake_llm.FakeLLM, a crewai BaseLLM subclass,
so the real Agent/Task/Crew machinery, output_pydantic parsing, guardrails and
retries, Flow routing, @human_feedback, @persist and handle_turn() all execute.

  uv run --locked test_offline.py
"""

from __future__ import annotations

import os
import sqlite3
import tempfile
from pathlib import Path
from uuid import uuid4

os.environ.pop("GROQ_API_KEY", None)
os.environ.pop("CREWAI_INTERACTIVE_REVIEW", None)
TMP = Path(tempfile.mkdtemp(prefix="crewai_triage_test_"))
os.environ["CREWAI_FLOW_DB"] = str(TMP / "flows.db")
os.environ.setdefault("CREWAI_STORAGE_DIR", str(TMP / "storage"))
os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
os.environ["OTEL_SDK_DISABLED"] = "true"

from crewai.flow.persistence.sqlite import SQLiteFlowPersistence  # noqa: E402

from fake_llm import FakeLLM  # noqa: E402
from triage_crew.crew import Classification, Reply, TriageCrew  # noqa: E402

PASSED = 0


def check(name: str, condition: bool, detail: str = "") -> None:
    global PASSED
    if not condition:
        raise AssertionError(f"FAIL {name} {detail}")
    PASSED += 1
    print(f"ok  {name}")


def run_crew(ticket: str, mode: str = "normal"):
    llm = FakeLLM(mode)
    crew = TriageCrew(llm).crew()
    output = crew.kickoff(inputs={"ticket": ticket})
    return crew, output, llm


def test_crew() -> None:
    crew, output, _ = run_crew("I was charged twice, please send my invoice")
    cls = crew.tasks[0].output.pydantic
    check("output_pydantic parses the classification", isinstance(cls, Classification) and cls.category == "billing" and cls.priority == "high", repr(cls))
    check("output_pydantic parses the reply", isinstance(output.pydantic, Reply) and "billing team" in output.pydantic.reply)
    check("task context: draft_reply lists classify_ticket", crew.tasks[1].context == [crew.tasks[0]])
    check("YAML limits loaded (max_iter, max_rpm, max_execution_time)",
          crew.agents[0].max_iter == 5 and crew.agents[0].max_rpm == 30 and crew.agents[0].max_execution_time == 60,
          f"{crew.agents[0].max_iter} {crew.agents[0].max_rpm} {crew.agents[0].max_execution_time}")
    check("crew max_rpm loaded", crew.max_rpm == 30)

    _, _, llm = run_crew("I want a refund for order A-1001", "bad_then_good")
    check("guardrail rejects a refund promise and the retry succeeds", llm.draft_calls == 2, f"drafts={llm.draft_calls}")

    try:
        run_crew("I want a refund for order A-1001", "always_bad")
        exhausted = False
    except Exception as exc:  # CrewAI raises once guardrail_max_retries is used up
        exhausted = "guardrail" in str(exc).lower()
    check("guardrail retries run out and the task fails", exhausted)


def test_flow() -> None:
    from support_flow import SupportTriageFlow, history_rows

    p = SQLiteFlowPersistence(str(TMP / "flows.db"))

    billing = SupportTriageFlow(persistence=p)
    billing.kickoff(inputs={"ticket": "I was charged twice, please send my invoice"})
    check("router sends billing to auto_reply", billing.state.status == "sent" and billing.state.history == ["received", "classified:billing", "sent"], str(billing.state.history))

    rejected = SupportTriageFlow(persistence=p, scripted_feedback="rejected")
    rejected.kickoff(inputs={"ticket": "I want a refund for order A-1001"})
    check("refund goes to human feedback; rejected closes it", rejected.state.status == "refund_rejected" and "awaiting_review" in rejected.state.history)

    source = SupportTriageFlow(persistence=p, scripted_feedback="rejected")
    source.kickoff(inputs={"ticket": "I want a refund for order A-1002"})
    src = source.state.id
    before = history_rows(p, src)
    check("source refund flow persisted as rejected", source.state.status == "refund_rejected" and before > 0)

    resumed = SupportTriageFlow(persistence=p, scripted_feedback="approved")
    resumed.kickoff(inputs={"id": src})
    after = history_rows(p, src)
    check("resume: same id loads the snapshot and keeps writing under it",
          resumed.state.id == src and resumed.state.ticket == source.state.ticket and after > before,
          f"{before}->{after}")

    before = history_rows(p, src)
    fork = SupportTriageFlow(persistence=p, scripted_feedback="approved")
    fork.kickoff(restore_from_state_id=src)
    check("fork: restore_from_state_id gets a new id and leaves the source history intact",
          fork.state.id != src and fork.state.ticket == source.state.ticket and history_rows(p, src) == before and history_rows(p, fork.state.id) > 0)

    check("usage_metrics exists on the flow", hasattr(billing, "usage_metrics"))


def test_conversation() -> None:
    from conversational_support import SupportChatFlow

    session = str(uuid4())
    first = SupportChatFlow().handle_turn("Where is my order A-1001?", session_id=session)
    second = SupportChatFlow().handle_turn("And a receipt?", session_id=session)
    other = SupportChatFlow().handle_turn("Hello?", session_id=str(uuid4()))
    check("handle_turn continues the same session", "turn 1" in str(first) and "turn 2" in str(second), f"{first!r} {second!r}")
    check("handle_turn with a new session id starts at turn 1", "turn 1" in str(other), repr(other))


def test_langgraph() -> None:
    from langgraph.checkpoint.sqlite import SqliteSaver

    from langgraph_version import build_graph, run

    conn = sqlite3.connect(TMP / "lg.db", check_same_thread=False)
    graph = build_graph(SqliteSaver(conn))
    billing = run(graph, "I was charged twice, please send my invoice", "t-billing")
    check("LangGraph: billing is sent", billing["status"] == "sent" and billing["category"] == "billing")
    approved = run(graph, "I want a refund for order A-1001", "t-refund-a", "approved")
    rejected = run(graph, "I want a refund for order A-1001", "t-refund-r", "rejected")
    check("LangGraph: refund pauses for review and resumes with the decision",
          approved["status"] == "refund_approved" and rejected["status"] == "refund_rejected")
    snap = graph.get_state({"configurable": {"thread_id": "t-refund-r"}})
    check("LangGraph: checkpoint keeps the history", snap.values["history"][-1] == "refund_rejected", str(snap.values.get("history")))


def test_knowledge() -> None:
    if os.getenv("SKIP_KNOWLEDGE") == "1":
        print("skip knowledge (SKIP_KNOWLEDGE=1)")
        return
    from knowledge_demo import build_knowledge

    hits = build_knowledge().query(["How many days of paid leave do employees get?"], results_limit=1)
    check("knowledge sources (txt/csv/json) index and answer with a local embedder", bool(hits) and "21 days" in str(hits[0].get("content", "")), str(hits)[:200])


if __name__ == "__main__":
    for test in (test_crew, test_flow, test_conversation, test_langgraph, test_knowledge):
        test()
    print(f"\n{PASSED} checks passed")
