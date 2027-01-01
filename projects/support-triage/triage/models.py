"""Pydantic v2 contracts for the API, ingested data and LLM output."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Category = Literal["billing", "technical", "account", "shipping", "returns"]
TicketCategory = Literal["billing", "technical", "account", "shipping", "returns", "other"]
Severity = Literal["low", "medium", "high"]
Priority = Literal["low", "medium", "high"]
Mode = Literal["offline", "groq", "groq_fallback"]

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=4000)]
TicketId = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{1,64}$")]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class TriageRequest(Strict):
    text: Text = Field(description="Synthetic support ticket text.")
    ticket_id: TicketId | None = Field(
        default=None, description="Optional idempotency key. Reusing it with the same ticket returns the saved run."
    )
    hitl: bool | None = Field(
        default=None, description="Project 2: pause for human approval when the ticket is escalated."
    )
    category_filter: Category | None = None
    severity_filter: Severity | None = None
    synthetic: bool = Field(
        default=False, description="Set true only for synthetic data. LangSmith tracing requires this flag."
    )

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "text": "The app crashes every time I try to open my order history.",
                    "synthetic": True,
                }
            ]
        },
    )


class Classification(Strict):
    category: TicketCategory
    confidence: float = Field(ge=0, le=1, allow_inf_nan=False)
    priority: Priority
    reason: str = Field(default="", max_length=1000)


class Citation(Strict):
    id: str
    kind: Literal["policy", "ticket"]
    title: str
    category: Category
    severity: Severity
    score: float


class Review(Strict):
    decision: Literal["approve", "reject"]
    reviewer: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    comment: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] = ""
    edited_response: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=4000)] | None = None

    @model_validator(mode="after")
    def check_edit(self):
        if self.decision == "reject" and self.edited_response is not None:
            raise ValueError("edited_response is only allowed when approving")
        return self


class ResumeRequest(Review):
    thread_id: TicketId


class TriageResponse(Strict):
    thread_id: str
    status: Literal["running", "completed", "escalated", "pending_approval", "approved", "rejected"]
    hitl: bool
    mode: Mode
    model: str | None = None
    category: TicketCategory | None = None
    confidence: float | None = None
    priority: Priority | None = None
    queue: str | None = None
    suggestion: str | None = None
    citations: list[Citation] = Field(default_factory=list)
    needs_human: bool = False
    escalation_reasons: list[str] = Field(default_factory=list)
    retrieval_attempts: int = 0
    final_response: str | None = None
    action: str | None = None
    review: Review | None = None
    warnings: list[str] = Field(default_factory=list)


class PendingApprovals(Strict):
    count: int
    items: list[TriageResponse]


class Document(Strict):
    id: TicketId
    kind: Literal["policy", "ticket"]
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)
    category: Category
    severity: Severity
    related_policy: str | None = None


class Health(Strict):
    status: Literal["ok", "unavailable"]
    database: Literal["ok", "unavailable"]
    pgvector: str | None = None
    knowledge_documents: int = 0
    mode: Literal["offline", "groq"]
