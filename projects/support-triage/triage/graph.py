"""LangGraph workflow shared by Project 1 and the Project 2 approval variant."""

from __future__ import annotations

from typing import Any, TypedDict

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from triage.config import Settings
from triage.models import Review
from triage.reasoning import (
    HUMAN,
    INJECTION,
    OUTAGE,
    PRIVACY,
    REFUND,
    SECURITY,
    URGENCY,
    Reasoner,
)
from triage.store import clean_text

MAX_REWRITES = 1


class TriageState(TypedDict, total=False):
    thread_id: str
    text: str
    hitl: bool
    synthetic: bool
    category_filter: str | None
    severity_filter: str | None
    query: str
    docs: list[dict]
    past_tickets: list[dict]
    relevant_docs: list[dict]
    relevant: bool
    retrieval_attempts: int
    category: str
    confidence: float
    priority: str
    queue: str
    refund: bool
    risk_reasons: list[str]
    suggestion: str
    citations: list[dict]
    needs_human: bool
    escalation_reasons: list[str]
    review: dict | None
    status: str
    final_response: str | None
    action: str | None
    mode: str
    model: str | None
    warnings: list[str]


class OfflineReplyModel(BaseChatModel):
    """Emit a deterministic reply as a message so offline runs also use messages mode."""

    @property
    def _llm_type(self) -> str:
        return "offline-template"

    def _generate(self, messages: list[BaseMessage], stop=None, run_manager=None, **kwargs) -> ChatResult:
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=str(messages[-1].content)))])


def initial_state(thread_id: str, request: dict, hitl: bool, reasoner: Reasoner) -> TriageState:
    text = clean_text(request["text"])
    return {
        "thread_id": thread_id,
        "text": text,
        "hitl": hitl,
        "synthetic": bool(request.get("synthetic", False)),
        "category_filter": request.get("category_filter"),
        "severity_filter": request.get("severity_filter"),
        "query": text,
        "docs": [],
        "past_tickets": [],
        "relevant_docs": [],
        "relevant": False,
        "retrieval_attempts": 0,
        "review": None,
        "status": "running",
        "final_response": None,
        "action": None,
        "mode": reasoner.mode,
        "model": reasoner.settings.groq_model if reasoner.mode == "groq" else None,
        "warnings": [],
    }


def citation(d: dict) -> dict:
    return {k: d[k] for k in ("id", "kind", "title", "category", "severity", "score")}


def merge_docs(first: list[dict], second: list[dict], k: int) -> list[dict]:
    merged: dict[str, dict] = {}
    for d in [*first, *second]:
        if d["id"] not in merged or d["score"] > merged[d["id"]]["score"]:
            merged[d["id"]] = d
    return sorted(merged.values(), key=lambda d: (-d["score"], d["id"]))[:k]


def fallback_fields(state: dict, warnings: list[str]) -> dict:
    if not warnings:
        return {}
    return {"warnings": [*state.get("warnings", []), *warnings], "mode": "groq_fallback"}


def build_graph(store: Any, reasoner: Reasoner, settings: Settings, checkpointer: Any = None):
    offline_messages = OfflineReplyModel()

    def retrieve(state: TriageState) -> dict:
        category = state.get("category_filter")
        severity = state.get("severity_filter")
        docs = store.search(state["query"], "policy", k=3, category=category, severity=severity)
        past = store.search(state["query"], "ticket", k=1, category=category, severity=severity)
        attempts = state.get("retrieval_attempts", 0) + 1
        if attempts > 1:
            docs = merge_docs(state.get("docs", []), docs, 3)
            past = merge_docs(state.get("past_tickets", []), past, 1)
        return {"docs": docs, "past_tickets": past, "retrieval_attempts": attempts}

    def grade(state: TriageState) -> dict:
        relevant = [d for d in state.get("docs", []) if d["score"] >= settings.relevance_threshold]
        past = [d for d in state.get("past_tickets", []) if d["score"] >= settings.relevance_threshold]
        return {
            "relevant": bool(relevant),
            "relevant_docs": [*relevant, *past] if relevant else [],
        }

    def rewrite(state: TriageState) -> dict:
        query, warnings = reasoner.rewrite(state)
        return {"query": query, **fallback_fields(state, warnings)}

    def after_grade(state: TriageState) -> str:
        if not state.get("relevant") and state.get("retrieval_attempts", 0) <= MAX_REWRITES:
            return "rewrite"
        return "classify"

    def classify(state: TriageState) -> dict:
        c, warnings = reasoner.classify(state)
        return {
            "category": c.category,
            "confidence": c.confidence,
            "priority": c.priority,
            **fallback_fields(state, warnings),
        }

    def route(state: TriageState) -> dict:
        text = state["text"]
        reasons: list[str] = []
        category = state["category"]
        priority = state["priority"]

        refund = bool(REFUND.search(text))
        if SECURITY.search(text):
            reasons.append("security risk")
            priority = "high"
        if PRIVACY.search(text):
            reasons.append("account deletion or privacy request")
            priority = "high"
        if OUTAGE.search(text):
            reasons.append("service outage")
            priority = "high"
        if refund:
            reasons.append("refund request")
        if HUMAN.search(text):
            reasons.append("customer requested a human")
        if INJECTION.search(text):
            reasons.append("possible prompt injection")
            priority = "high"
        if URGENCY.search(text):
            reasons.append("urgent or legal escalation")
            priority = "high"

        if category == "other":
            queue = "general-support"
        elif SECURITY.search(text):
            queue = "security"
        elif PRIVACY.search(text):
            queue = "privacy"
        else:
            queue = category + "-support"
        return {"priority": priority, "queue": queue, "refund": refund, "risk_reasons": reasons}

    def suggest(state: TriageState) -> dict:
        docs = state.get("relevant_docs", [])
        answer, cited, warnings = reasoner.suggest(state)
        update = fallback_fields(state, warnings)
        if reasoner.mode == "offline" or warnings or not docs:
            offline_messages.invoke([HumanMessage(content=answer)], config={"run_name": "offline_suggestion"})
        lookup = {d["id"]: d for d in docs}
        citations = [citation(lookup[c]) for c in cited if c in lookup]

        # Attach a similar past ticket as supporting evidence when it matches a cited policy.
        cited_set = {c["id"] for c in citations}
        for d in docs:
            if d["kind"] == "ticket" and d.get("related_policy") in cited_set:
                citations.append(citation(d))
        return {"suggestion": answer, "citations": citations, **update}

    def decide(state: TriageState) -> dict:
        reasons = list(state.get("risk_reasons", []))
        priority = state["priority"]
        if state["category"] == "other":
            reasons.append("unknown category")
        if state["confidence"] < settings.confidence_threshold:
            reasons.append("low confidence")
        if not state.get("relevant"):
            reasons.append("no relevant knowledge")
        if state.get("warnings"):
            reasons.append("model fallback")

        # A retrieved high-severity policy raises priority only when it is actually cited.
        if any(c["severity"] == "high" for c in state.get("citations", [])):
            priority = "high"
        if priority == "high" and not any(
            r in reasons for r in (
                "security risk", "account deletion or privacy request", "service outage",
                "possible prompt injection", "urgent or legal escalation",
            )
        ):
            reasons.append("high priority")

        reasons = list(dict.fromkeys(reasons))
        needs_human = bool(reasons)
        queue = state["queue"]
        return {
            "priority": priority,
            "queue": queue,
            "needs_human": needs_human,
            "escalation_reasons": reasons,
        }

    def after_decide(state: TriageState) -> str:
        if state.get("needs_human") and state.get("hitl"):
            return "human_approval"
        return "finalize"

    def human_approval(state: TriageState) -> dict:
        # This node restarts from the top on resume. Keep all side effects out of it.
        raw = interrupt({
            "thread_id": state["thread_id"],
            "question": "Approve or reject the suggested resolution?",
            "category": state["category"],
            "priority": state["priority"],
            "reasons": state["escalation_reasons"],
            "suggestion": state["suggestion"],
            "citations": [c["id"] for c in state.get("citations", [])],
        })
        review = Review.model_validate(raw)
        return {"review": review.model_dump()}

    def finalize(state: TriageState) -> dict:
        review = state.get("review")
        if review:
            if review["decision"] == "approve":
                return {
                    "status": "approved",
                    "final_response": review.get("edited_response") or state["suggestion"],
                    "action": "simulated_refund_approved" if state.get("refund") else "simulated_resolution_approved",
                }
            return {
                "status": "rejected",
                "final_response": (
                    "The suggested resolution was not approved. "
                    "A support specialist will follow up on this ticket."
                ),
                "action": "manual_follow_up",
            }
        if state.get("needs_human"):
            return {
                "status": "escalated",
                "final_response": None,
                "action": "escalated_to_" + state["queue"],
            }
        return {
            "status": "completed",
            "final_response": state["suggestion"],
            "action": "simulated_reply",
        }

    g = StateGraph(TriageState)
    nodes = {
        "retrieve": retrieve,
        "grade": grade,
        "rewrite": rewrite,
        "classify": classify,
        "route": route,
        "suggest": suggest,
        "decide": decide,
        "human_approval": human_approval,
        "finalize": finalize,
    }
    for name, fn in nodes.items():
        g.add_node(name, fn)
    g.add_edge(START, "retrieve")
    g.add_edge("retrieve", "grade")
    g.add_conditional_edges("grade", after_grade, {"rewrite": "rewrite", "classify": "classify"})
    g.add_edge("rewrite", "retrieve")
    g.add_edge("classify", "route")
    g.add_edge("route", "suggest")
    g.add_edge("suggest", "decide")
    g.add_conditional_edges(
        "decide", after_decide, {"human_approval": "human_approval", "finalize": "finalize"}
    )
    g.add_edge("human_approval", "finalize")
    g.add_edge("finalize", END)
    return g.compile(checkpointer=checkpointer, name="support_triage")
