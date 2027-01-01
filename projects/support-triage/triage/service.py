"""Ticket lifecycle shared by the HTTP API and the evaluator."""

from __future__ import annotations

import json
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any
from uuid import uuid4

from langgraph.types import Command
from langsmith import tracing_context

from triage.config import Settings
from triage.graph import build_graph, initial_state
from triage.models import ResumeRequest, TriageRequest, TriageResponse
from triage.reasoning import Reasoner, message_text


class NotFound(LookupError):
    pass


class Conflict(RuntimeError):
    pass


@contextmanager
def trace_scope(settings: Settings, synthetic: bool):
    enabled = bool(settings.tracing and synthetic)
    with tracing_context(enabled=enabled, project_name=settings.langsmith_project):
        yield


class TriageService:
    def __init__(self, store: Any, reasoner: Reasoner, settings: Settings, checkpointer: Any):
        self.store = store
        self.reasoner = reasoner
        self.settings = settings
        self.graph = build_graph(store, reasoner, settings, checkpointer)

    def config(self, thread_id: str, synthetic: bool = False) -> dict:
        return {
            "configurable": {"thread_id": thread_id},
            "recursion_limit": 25,
            "run_name": "support_triage",
            "tags": ["support-triage", "synthetic" if synthetic else "untraced"],
            "metadata": {"synthetic": synthetic, "prompt_version": "v1"},
        }

    def _snapshot(self, thread_id: str):
        return self.graph.get_state(self.config(thread_id))

    def _ticket(self, thread_id: str) -> dict:
        ticket = self.store.get_ticket(thread_id)
        if ticket is None:
            raise NotFound(thread_id)
        return ticket

    def _response(self, thread_id: str, ticket: dict, snapshot=None) -> TriageResponse:
        snap = snapshot if snapshot is not None else self._snapshot(thread_id)
        v = dict(snap.values or {})
        status = v.get("status", "running")
        if snap.next:
            status = "pending_approval" if _interrupted(snap) else "running"
        return TriageResponse(
            thread_id=thread_id,
            status=status,
            hitl=ticket["hitl"],
            mode=v.get("mode", self.reasoner.mode),
            model=v.get("model"),
            category=v.get("category"),
            confidence=v.get("confidence"),
            priority=v.get("priority"),
            queue=v.get("queue"),
            suggestion=v.get("suggestion"),
            citations=v.get("citations", []),
            needs_human=v.get("needs_human", False),
            escalation_reasons=v.get("escalation_reasons", []),
            retrieval_attempts=v.get("retrieval_attempts", 0),
            final_response=v.get("final_response"),
            action=v.get("action"),
            review=v.get("review"),
            warnings=v.get("warnings", []),
        )

    def get(self, thread_id: str) -> TriageResponse:
        return self._response(thread_id, self._ticket(thread_id))

    def _sync(self, thread_id: str) -> TriageResponse:
        ticket = self._ticket(thread_id)
        response = self._response(thread_id, ticket)
        self.store.save_ticket(thread_id, {**ticket, "status": response.status})
        return response

    def pending(self) -> list[TriageResponse]:
        result = []
        for status in ("pending_approval", "running"):
            for thread_id, ticket in self.store.list_tickets(status):
                response = self._response(thread_id, ticket)
                if response.status == "pending_approval":
                    result.append(response)
        return sorted(result, key=lambda r: r.thread_id)

    def _prepare(self, request: TriageRequest, thread_id: str) -> tuple[Any, bool]:
        """Return the graph input and whether there is work to run."""
        hitl = self.settings.hitl_default if request.hitl is None else request.hitl
        payload = request.model_dump(exclude={"ticket_id", "hitl"})
        ticket = self.store.get_ticket(thread_id)
        if ticket is None:
            ticket = {"request": payload, "hitl": hitl, "status": "running", "review": None}
            self.store.save_ticket(thread_id, ticket)
            return initial_state(thread_id, payload, hitl, self.reasoner), True
        if ticket["request"] != payload or ticket["hitl"] != hitl:
            raise Conflict("ticket_id already exists with a different request")

        snap = self._snapshot(thread_id)
        if not snap.values and not snap.next:
            return initial_state(thread_id, payload, hitl, self.reasoner), True
        if _interrupted(snap):
            if ticket.get("review"):
                return Command(resume=ticket["review"]), True
            return None, False
        if snap.next:
            return None, True  # Continue an interrupted run from its last checkpoint.
        return None, False

    @contextmanager
    def start_ticket(self, request: TriageRequest):
        thread_id = request.ticket_id or uuid4().hex
        with self.store.lock(thread_id):
            graph_input, work = self._prepare(request, thread_id)
            yield thread_id, graph_input, work

    def submit(self, request: TriageRequest) -> TriageResponse:
        with self.start_ticket(request) as (thread_id, graph_input, work):
            if work:
                with trace_scope(self.settings, request.synthetic):
                    self.graph.invoke(
                        graph_input,
                        self.config(thread_id, request.synthetic),
                        durability="sync",
                    )
            return self._sync(thread_id)

    def stream_events(self, request: TriageRequest, thread_id: str, graph_input: Any,
                      work: bool) -> Iterator[str]:
        yield sse("start", {"thread_id": thread_id, "mode": self.reasoner.mode})
        if work:
            with trace_scope(self.settings, request.synthetic):
                for mode, data in self.graph.stream(
                    graph_input,
                    self.config(thread_id, request.synthetic),
                    stream_mode=["updates", "messages"],
                    durability="sync",
                ):
                    if mode == "messages":
                        message, metadata = data
                        if metadata.get("langgraph_node") != "suggest":
                            continue
                        if message.type not in ("ai", "AIMessageChunk"):
                            continue
                        text = message_text(message)
                        if text:
                            yield sse("message", {"node": "suggest", "content": text})
                    elif mode == "updates":
                        for node in data:
                            if node == "__interrupt__":
                                yield sse("interrupt", {"thread_id": thread_id})
                            else:
                                yield sse("step", {"node": node})
        response = self._sync(thread_id)
        yield sse("final", response.model_dump())

    def resume(self, request: ResumeRequest) -> TriageResponse:
        thread_id = request.thread_id
        with self.store.lock(thread_id):
            ticket = self._ticket(thread_id)
            snap = self._snapshot(thread_id)
            review = request.model_dump(exclude={"thread_id"})
            previous = ticket.get("review")

            if _interrupted(snap):
                if previous and previous != review:
                    raise Conflict("A different review decision is already being applied")
                graph_input: Any = Command(resume=review)
            elif previous and snap.next and ticket.get("hitl"):
                # Recover a review that was interrupted after LangGraph consumed the decision.
                if previous != review:
                    raise Conflict("A different review decision is already being applied")
                graph_input = None
            else:
                raise Conflict("Ticket is not waiting for approval")

            self.store.save_ticket(thread_id, {**ticket, "status": "running", "review": review})
            synthetic = bool(ticket["request"].get("synthetic"))
            with trace_scope(self.settings, synthetic):
                self.graph.invoke(
                    graph_input, self.config(thread_id, synthetic), durability="sync"
                )
            return self._sync(thread_id)


def _interrupted(snapshot) -> bool:
    return bool(getattr(snapshot, "interrupts", ())) or any(
        getattr(task, "interrupts", ()) for task in getattr(snapshot, "tasks", ())
    )


def sse(event: str, data: dict) -> str:
    return f"event: {event}\n" + f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
