"""OpenAI Agents SDK: agent, function tool, handoff, input guardrail, session memory.

Needs:  pip install openai-agents
Env:    GROQ_API_KEY. Groq exposes an OpenAI-compatible Chat Completions endpoint, so the SDK
        can drive open-weight models through OpenAIChatCompletionsModel.
        AGENTS_MODEL overrides the model (default: llama-3.3-70b-versatile).

The SDK's built-in tracing exports to OpenAI's tracing backend; this example disables it
when no OpenAI key should be used. Use a third-party tracing processor for other backends.

Without GROQ_API_KEY the script builds the agents and prints their structure only.
Run:  python openai_agents_sdk_groq.py
"""
import asyncio
import os

from openai import AsyncOpenAI
from pydantic import BaseModel

from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    OpenAIChatCompletionsModel,
    RunContextWrapper,
    Runner,
    SQLiteSession,
    TResponseInputItem,
    function_tool,
    input_guardrail,
    set_tracing_disabled,
)

set_tracing_disabled(True)


def groq_model() -> OpenAIChatCompletionsModel | None:
    if not os.getenv("GROQ_API_KEY"):
        return None
    client = AsyncOpenAI(base_url="https://api.groq.com/openai/v1", api_key=os.environ["GROQ_API_KEY"])
    return OpenAIChatCompletionsModel(model=os.getenv("AGENTS_MODEL", "llama-3.3-70b-versatile"),
                                      openai_client=client)


@function_tool
def refund_window() -> str:
    """Return the refund policy window in days."""
    return "Refunds are available within 7 days of purchase if the course is not completed."


class TopicCheck(BaseModel):
    is_support_question: bool
    reason: str


def build_agents():
    model = groq_model()
    kwargs = {"model": model} if model else {}

    guardrail_agent = Agent(
        name="Topic guardrail",
        instructions="Decide whether the user asks about courses, billing, refunds or support.",
        output_type=TopicCheck,
        **kwargs,
    )

    @input_guardrail
    async def support_only(ctx: RunContextWrapper[None], agent: Agent,
                           user_input: str | list[TResponseInputItem]) -> GuardrailFunctionOutput:
        result = await Runner.run(guardrail_agent, user_input, context=ctx.context)
        check = result.final_output
        return GuardrailFunctionOutput(output_info=check, tripwire_triggered=not check.is_support_question)

    refund_agent = Agent(
        name="Refund specialist",
        handoff_description="Handles refund policy questions.",
        instructions="Answer refund questions using the refund_window tool.",
        tools=[refund_window],
        **kwargs,
    )
    triage_agent = Agent(
        name="Support triage",
        instructions="Answer general support questions. Hand refund questions to the Refund specialist.",
        handoffs=[refund_agent],
        input_guardrails=[support_only],
        **kwargs,
    )
    return triage_agent, refund_agent


async def main():
    triage, refund = build_agents()
    print("triage handoffs:", [h.name for h in triage.handoffs])
    print("refund tools:", [t.name for t in refund.tools])
    print("triage input guardrails:", len(triage.input_guardrails))

    if not os.getenv("GROQ_API_KEY"):
        print("GROQ_API_KEY not set: skipping Runner.run().")
        return

    session = SQLiteSession("support-user-1", "agents_sessions.db")  # conversation memory
    for question in ("What is the refund window?", "Write me a poem about the sea"):
        try:
            result = await Runner.run(triage, question, session=session)
            print(f"Q: {question}\nA: {result.final_output}  (last agent: {result.last_agent.name})")
        except InputGuardrailTripwireTriggered:
            print(f"Q: {question}\nBlocked by input guardrail.")


if __name__ == "__main__":
    asyncio.run(main())
