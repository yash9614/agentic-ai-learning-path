"""Deterministic stand-in for a chat model, so the demo and its tests run without API keys.

CrewAI lets an Agent take any ``crewai.llms.base_llm.BaseLLM`` subclass, so a fake
model exercises the real Agent / Task / Crew machinery (prompts, output_pydantic
parsing, guardrails and retries) with fixed answers.

Modes:
  normal        classify by keywords, draft a sensible reply
  bad_then_good the first reply draft promises a refund (guardrail rejects it),
                later drafts are fine: shows guardrail retries
  always_bad    every reply draft is invalid: shows guardrail retries running out
"""

from __future__ import annotations

import json
import re
from typing import Any

from crewai.llms.base_llm import BaseLLM

KEYWORDS = {
    "refund": ["refund", "money back", "cancel my order"],
    "billing": ["invoice", "charged", "charge", "billing", "payment", "receipt"],
    "technical": ["error", "crash", "bug", "not working", "login", "password", "broken"],
}


def classify_keywords(ticket: str) -> tuple[str, str]:
    text = ticket.lower()
    for category, words in KEYWORDS.items():
        if any(w in text for w in words):
            priority = "high" if any(w in text for w in ("urgent", "asap", "twice", "crash")) else "normal"
            return category, priority
    return "general", "low"


class FakeLLM(BaseLLM):
    mode: str = "normal"
    calls: int = 0
    draft_calls: int = 0

    def __init__(self, mode: str = "normal", **kwargs: Any):
        super().__init__(model=f"fake/{mode}", **kwargs)
        self.mode = mode

    def supports_function_calling(self) -> bool:
        return False

    def call(self, messages, tools=None, callbacks=None, available_functions=None, from_task=None, from_agent=None, response_model=None):
        self.calls += 1
        text = messages if isinstance(messages, str) else "\n".join(str(m.get("content", "")) for m in messages)
        ticket_match = re.search(r"Ticket:\s*(.+)", text)
        ticket = ticket_match.group(1).strip() if ticket_match else text
        ticket = re.split(r"\s+(?:Categories:|The classification)", ticket)[0]
        category, priority = classify_keywords(ticket)

        if "Draft a reply" in text:
            self.draft_calls += 1
            bad = self.mode == "always_bad" or (self.mode == "bad_then_good" and self.draft_calls == 1)
            if bad:
                reply = "Your refund has been approved and the money is on its way."
            else:
                reply = {
                    "refund": "Thanks for reaching out. I have passed your refund request to our billing team for review.",
                    "billing": "Thanks for flagging this. Our billing team will check the charge on your account.",
                    "technical": "Sorry for the trouble. Please try signing out and back in; our technical team is looking into it.",
                    "general": "Thanks for your message. A support specialist will get back to you shortly.",
                }[category]
            answer = json.dumps({"category": category, "reply": reply})
        else:
            answer = json.dumps({"category": category, "priority": priority, "reason": "keyword match (fake model)"})
        return f"```json\n{answer}\n```"
