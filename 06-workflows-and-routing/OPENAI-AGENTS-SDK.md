# OpenAI Agents SDK with Open-Weight Models (Groq / Hugging Face endpoints)

> A practical guide to the OpenAI Agents SDK, verified against **openai-agents 0.20.0**. Despite the name, the SDK can run open-weight models through any OpenAI-compatible Chat Completions endpoint, including Groq and locally served Hugging Face models (vLLM, TGI, Ollama). Runnable file: [`examples/review-gaps/openai_agents_sdk_groq.py`](../examples/review-gaps/openai_agents_sdk_groq.py).

Related: [LangChain Agents: ReAct to Deep Agents](../03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md) · [CrewAI Crews & Flows](CREWAI-CREWS-AND-FLOWS.md) · [Framework Decision Matrices](../08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md) · [MCP & A2A](../07-mcp-integration/A2A-AND-MCP-INTEROPERABILITY.md)

---

## 1. Core concepts

| Concept | What it is |
|---------|------------|
| `Agent` | Instructions + model + tools + handoffs + guardrails (+ optional `output_type`) |
| `Runner` | Runs the agent loop: call model, execute tools, follow handoffs, stop at the final output (`Runner.run`, `run_sync`, `run_streamed`) |
| `@function_tool` | Turns a Python function into a tool; the schema comes from type hints and the docstring |
| Handoffs | An agent delegates to another agent, which takes over the conversation |
| Agents as tools | An agent calls another agent like a tool and keeps control (`agent.as_tool(...)`) |
| Guardrails | Input, output and tool guardrails that can trip a "tripwire" and stop the run |
| Sessions | Conversation memory across runs (`SQLiteSession`) |
| Tracing | Built-in traces of LLM calls, tools, handoffs and guardrails |
| MCP | `HostedMCPTool` and MCP server integrations for external tools |

```mermaid
flowchart LR
    U[User input] --> IG[Input guardrails]
    IG -->|pass| T[Triage agent]
    IG -->|tripwire| X[InputGuardrailTripwireTriggered]
    T -->|handoff| R[Refund specialist]
    T --> FT[Function tools]
    R --> FT2[refund_window tool]
    R --> O[Final output]
    T --> O
```

## 2. Using Groq (open-weight) instead of OpenAI models

```python
import os
from openai import AsyncOpenAI
from agents import OpenAIChatCompletionsModel

client = AsyncOpenAI(base_url="https://api.groq.com/openai/v1", api_key=os.environ["GROQ_API_KEY"])
model = OpenAIChatCompletionsModel(model="llama-3.3-70b-versatile", openai_client=client)
```

For a local Hugging Face model served by vLLM, point `base_url` at it (for example `http://localhost:8000/v1`) and use the served model name. Tool calling quality depends on the model and the server's tool-call parser, so test tool use before relying on it. OpenAI models remain a drop-in alternative by passing `model="gpt-..."` directly.

## 3. Function tool, handoff and guardrail

```python
from agents import (Agent, GuardrailFunctionOutput, Runner, RunContextWrapper,
                    TResponseInputItem, function_tool, input_guardrail)
from pydantic import BaseModel

@function_tool
def refund_window() -> str:
    """Return the refund policy window in days."""
    return "Refunds are available within 7 days of purchase if the course is not completed."

class TopicCheck(BaseModel):
    is_support_question: bool
    reason: str

guardrail_agent = Agent(name="Topic guardrail", output_type=TopicCheck, model=model,
                        instructions="Decide whether the user asks about courses, billing, refunds or support.")

@input_guardrail
async def support_only(ctx: RunContextWrapper, agent: Agent, user_input) -> GuardrailFunctionOutput:
    result = await Runner.run(guardrail_agent, user_input, context=ctx.context)
    check = result.final_output
    return GuardrailFunctionOutput(output_info=check, tripwire_triggered=not check.is_support_question)

refund_agent = Agent(name="Refund specialist", model=model, tools=[refund_window],
                     handoff_description="Handles refund policy questions.",
                     instructions="Answer refund questions using the refund_window tool.")

triage_agent = Agent(name="Support triage", model=model, handoffs=[refund_agent],
                     input_guardrails=[support_only],
                     instructions="Answer general support questions. Hand refund questions to the Refund specialist.")
```

Run with session memory:

```python
from agents import InputGuardrailTripwireTriggered, SQLiteSession

session = SQLiteSession("support-user-1", "agents_sessions.db")
try:
    result = await Runner.run(triage_agent, "What is the refund window?", session=session)
    print(result.final_output, result.last_agent.name)
except InputGuardrailTripwireTriggered:
    print("Blocked by input guardrail.")
```

Verified offline: the agents build correctly (`triage handoffs: ['Refund specialist']`, `refund tools: ['refund_window']`, one input guardrail). Model calls were not run here because no Groq key was available.

## 4. Handoffs vs agents-as-tools

| | Handoff | Agent as tool |
|--|---------|---------------|
| Control | Passes to the other agent | Stays with the calling agent |
| Conversation | The new agent sees the history (optionally filtered) | The caller sends a generated input |
| Use | Routing to a specialist that owns the reply | Manager that combines several specialists' outputs |

This mirrors LangGraph supervisor vs agent-as-tool designs and CrewAI hierarchical crews.

## 5. Guardrails and safety

- **Input guardrails** run on user input (topic checks, injection detection, PII).
- **Output guardrails** check the final answer (policy, format, leakage).
- **Tool guardrails** validate tool arguments and results.
- Guardrails are not authorization. Enforce permissions and approvals in deterministic code, as in [Production Approvals](PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md).
- A guardrail that itself calls an LLM adds latency and cost, and can be fooled; combine with deterministic checks.

## 6. Sessions and memory

`SQLiteSession(session_id, db_path)` stores conversation items in SQLite and replays them on the next `Runner.run(..., session=session)`. Use one `session_id` per conversation. For production, use a server database-backed session implementation and apply retention rules.

## 7. Tracing

Tracing is on by default and exports to OpenAI's tracing backend. If you do not want data sent there, disable it with `set_tracing_disabled(True)` (as the example does) or register your own processors with `set_trace_processors([...])` / `add_trace_processor(...)` to send spans to another observability backend. Treat traces like logs: they contain prompts and tool outputs.

## 8. Production practices

- Pin `openai-agents` and test upgrades; the SDK evolves quickly.
- Set `max_turns` on `Runner.run` to bound loops.
- Prefer structured outputs (`output_type=PydanticModel`) for classification and routing.
- Keep tools narrow, typed and side-effect safe; require approval for risky tools.
- Evaluate handoff accuracy and tool selection on a golden set.

## 9. Key takeaways

- Agent + Runner + tools + handoffs + guardrails + sessions is the whole core model.
- Open-weight models work through `OpenAIChatCompletionsModel` and an OpenAI-compatible endpoint.
- Handoffs transfer control; agents-as-tools keep it.
- Decide tracing destination before sending real user data.

## 10. Common mistakes

- Assuming the SDK only works with OpenAI models.
- Leaving default tracing on when data must not leave your environment.
- Using a handoff where the manager must combine results (use agents-as-tools).
- Relying on LLM guardrails as the only security control.
