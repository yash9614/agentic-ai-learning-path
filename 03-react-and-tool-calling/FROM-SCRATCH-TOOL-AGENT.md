# Building a Tool-Calling Agent from Scratch (CoT Loop) & Function Calling

> Source material: `full-stack-ai-with-python/weather_agent/` (`agent.py`, `main.py`) and `prompts/cot.py`, plus `generative-ai-mastery/Materials/OpenAI/Openai-demo/openaidemo2.ipynb` (function calling) from [Nrish_Karik_SataDience](https://github.com/yash9614/Nrish_Karik_SataDience). Keys come from `.env`; none are copied here.

This guide shows what happens **inside** an agent loop before frameworks hide it: a system prompt, a structured step format, a tool registry, and a Python loop.

## 1. From Chain-of-Thought to an Agent

`prompts/cot.py` teaches the model to answer **one step at a time** in JSON:

```json
{ "step": "START" | "PLAN" | "OUTPUT", "content": "string" }
```

- `START`: the user input.
- `PLAN`: one reasoning step (can repeat many times).
- `OUTPUT`: the final answer.

The program loops: it sends the history, reads the step, appends it, and stops only on `OUTPUT`. For the example `2 + 3 * 5 / 10`, the model walks through BODMAS one operation per PLAN step.

`weather_agent/agent.py` adds **actions**. Two new steps appear:

- `TOOL`: the model asks to call a tool with an input.
- `OBSERVE`: your code runs the tool and feeds the result back.

```mermaid
flowchart TD
    U[User input] --> S[START]
    S --> P[PLAN<br/>one reasoning step]
    P -->|more planning| P
    P -->|needs external data| T[TOOL<br/>tool name + input]
    T --> X[Your code runs the tool<br/>from the registry]
    X --> O[OBSERVE<br/>tool result added to history]
    O --> P
    P -->|done| OUT[OUTPUT<br/>final answer]
    P -. step limit .-> STOP[Stop safely]
```

## 2. The pieces of the loop

**Structured step schema (Pydantic).** Structured outputs make every model reply parseable:

```python
from typing import Optional
from pydantic import BaseModel, Field

class Step(BaseModel):
    step: str = Field(..., description="PLAN, TOOL, OUTPUT, ...")
    content: Optional[str] = None
    tool: Optional[str] = None
    input: Optional[str] = None
```

The reference calls `client.chat.completions.parse(..., response_format=Step)` and reads `message.parsed`.

**Tool registry.** Tools are plain functions keyed by name:

```python
import requests

def get_weather(city: str) -> str:
    r = requests.get(f"https://wttr.in/{city.lower()}?format=%C+%t", timeout=10)
    return f"The weather in {city} is {r.text}" if r.status_code == 200 else "Something went wrong"

available_tools = {"get_weather": get_weather}
```

**Loop logic (simplified):**

```python
import json

MAX_STEPS = 12

def run_agent(history, client):
    for _ in range(MAX_STEPS):
        resp = client.chat.completions.parse(model="gpt-4o", response_format=Step, messages=history)
        msg = resp.choices[0].message
        history.append({"role": "assistant", "content": msg.content})
        s = msg.parsed
        if s.step == "TOOL":
            tool = available_tools.get(s.tool)
            result = tool(s.input) if tool else f"Unknown tool: {s.tool}"
            history.append({"role": "developer", "content": json.dumps(
                {"step": "OBSERVE", "tool": s.tool, "input": s.input, "output": result})})
        elif s.step == "OUTPUT":
            return s.content
        # START and PLAN: just continue
    return "Stopped: step limit reached."
```

## 3. Lessons and pitfalls from the reference

| Observation | Why it matters | Better practice |
|-------------|----------------|-----------------|
| The prompt's JSON format lists `START \| PLAN \| OUTPUT \| TOOL`, but examples use `OBSERVE`; the OBSERVE step is labelled `"step": "PLAN"` in the example | Inconsistent examples confuse the model | Keep the format list and examples consistent |
| Output is constrained to JSON, but tool names are not constrained to known tools | `available_tools[tool_to_call]` raises `KeyError` for unknown names | Look up safely and return an error observation so the model can recover |
| No maximum step count | A model that keeps planning loops forever and burns tokens | Add `MAX_STEPS`, timeouts, and repeated-call detection |
| `run_command` runs any string with `os.system` | Prompt injection or a bad plan can execute destructive commands | Remove it, or allowlist commands and require human approval |
| Tool errors are not handled | An exception crashes the loop | Catch tool errors and return them as observations |
| `requests.get` without timeout | A hung tool hangs the agent | Set timeouts |
| `main.py` is a plain single LLM call | Useful baseline: no tools means no live weather | Compare answers with and without tools |

## 4. Prompted loop vs native tool calling vs LangGraph

| Approach | How the model asks for a tool | Pros | Cons |
|----------|------------------------------|------|------|
| **Prompted CoT loop** (this guide) | JSON step with `tool` and `input`, enforced by structured output | Transparent; works with any model that supports JSON schemas; teaches the mechanics | You write parsing, dispatch, limits and error handling |
| **Native tool calling** (`tools=[...]`) | Model returns structured `tool_calls` with arguments | Reliable argument schemas, parallel calls, supported by frameworks | Tied to provider support; less visible reasoning |
| **LangGraph** (`bind_tools` + `ToolNode` + conditional edge) | Native tool calls routed by the graph | State, checkpointing, streaming, HITL, retries | More framework concepts to learn |

Native tool calling, modern form:

```python
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get current weather for a city",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
        },
    },
}]

resp = client.chat.completions.create(model="gpt-4o-mini", messages=messages, tools=tools)
call = resp.choices[0].message.tool_calls
```

The legacy function-calling demo (`openaidemo2.ipynb`) uses `functions=` and `function_call`, then appends a `role: "function"` message. Two lessons:

1. **Parse arguments with `json.loads`, never `eval`.** The notebook uses `eval(response['function_call']['arguments'])`; `eval` executes arbitrary Python if the arguments are manipulated.
2. **The tool result goes back with the call id.** Modern APIs use `role: "tool"` with `tool_call_id`; legacy used `role: "function"` with the function name.

## 5. LangChain agents (reference notebook view)

`LangChain_Complete_Notebook.ipynb` builds a ReAct agent with `initialize_agent`, `load_tools(["wikipedia", "llm-math"])` and `AgentType.ZERO_SHOT_REACT_DESCRIPTION`. `llm-math` itself calls an LLM, so the notebook passes `llm=llm` to `load_tools`. `initialize_agent` is legacy; current LangChain uses `create_agent` (or LangGraph's prebuilt agents). The loop is the same: the model picks a tool, the tool runs, the observation is appended, repeat until a final answer.

## Practice

- [ ] Rebuild the CoT loop with a step limit and safe tool lookup.
- [ ] Replace `run_command` with a safe calculator tool.
- [ ] Implement the same weather agent with native tool calling and compare reliability.
- [ ] Port it to LangGraph with `ToolNode` and a checkpointer.

## Interview Questions

1. What are the START, PLAN, TOOL, OBSERVE and OUTPUT steps?
2. Why use structured outputs for agent steps?
3. Why is exposing `os.system` to an agent dangerous?
4. Prompted loop vs native tool calling — trade-offs?
5. Why is `eval` on tool arguments unsafe, and what replaces it?

**Next:** [Diagrams & Decision Matrices](../08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md) · [Debugging Scenarios](../08-projects-and-interview/DEBUGGING-SCENARIOS.md)
