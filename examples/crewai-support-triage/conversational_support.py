"""Conversational support flow: handle_turn() processes the next chat message.

@human_feedback reviews a step's output (approve / reject). handle_turn() is for
the next user message in a chat. The session id is the persisted state id, so a
later turn with the same session id continues the same conversation.

With GROQ_API_KEY the built-in conversational route answers with the Groq model.
Without it, this demo uses a deterministic reply so it runs offline.
"""

from __future__ import annotations

import os
from uuid import uuid4

from crewai.flow import ConversationConfig
from crewai.flow.flow import Flow, listen, start
from crewai.flow.persistence import persist

from support_flow import default_persistence


@ConversationConfig(system_prompt="You are a concise customer-support assistant.")
@persist()
class SupportChatFlow(Flow):
    def __init__(self, **kwargs):
        super().__init__(persistence=default_persistence(), **kwargs)

    def converse_turn(self, context=None):
        """Override the built-in chat handler so the demo can answer offline."""
        messages = getattr(self.state, "messages", []) or []
        user_messages = [m for m in messages if getattr(m, "role", None) == "user"]
        last = getattr(user_messages[-1], "content", "") if user_messages else ""
        if os.getenv("GROQ_API_KEY"):
            from crewai import LLM

            history = [{"role": m.role, "content": m.content} for m in messages]
            answer = LLM(model=os.getenv("CREWAI_MODEL", "groq/llama-3.3-70b-versatile"), temperature=0).call(
                [{"role": "system", "content": "You are a concise customer-support assistant."}] + history
            )
        else:
            answer = f"(offline reply, turn {len(user_messages)}) Thanks, I noted: {last}"
        return answer


def demo() -> None:
    session = str(uuid4())
    for message in ("Where is my order A-1001?", "And how do I get a receipt?"):
        flow = SupportChatFlow()
        answer = flow.handle_turn(message, session_id=session)
        print(f"user: {message}\nbot:  {answer}")
    other = SupportChatFlow().handle_turn("Hello?", session_id=str(uuid4()))
    print(f"new session bot: {other}")


if __name__ == "__main__":
    demo()
