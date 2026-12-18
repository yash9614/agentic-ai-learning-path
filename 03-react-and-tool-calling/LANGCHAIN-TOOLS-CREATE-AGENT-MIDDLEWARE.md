# LangChain Tools, `create_agent` & Agent Middleware

> Source: [telusko-aliens/agentic-ai-engineering-with-python](https://github.com/telusko-aliens/agentic-ai-engineering-with-python) — `LangChain Tools and Agents 30-08-2026`, `Tool Calling (Part-2) 05-09-2026`, `Agent Middleware 06-09-2026`, `Agent Middleware (Part - 2) 12-09-2026`.

This guide follows the course path: **why tools → define tools → bind tools → manual loop → `create_agent` → memory, streaming, structured output → middleware**.

## 1. Why tools?

`why-tool.py` asks the model "What is the time right now in Mumbai?" and "What is 98765 multiplied by 43210?". The model cannot know the current time and may miscalculate large multiplications (the script prints the correct Python result for comparison). Tools give the model **live data and exact computation**.

## 2. Defining tools

```python
from langchain_core.tools import tool

@tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers and return the exact result."""
    return a * b

print(multiply.name, multiply.description, multiply.args)
print(multiply.invoke({"a": 98765, "b": 43210}))
```

- The **docstring becomes the tool description** the model reads to decide when to use it.
- **Type hints** define the argument schema.
- Tools can be called directly with `.invoke({...})` for testing.
- Return a helpful message for unknown inputs (e.g. unknown city) instead of raising, so the agent can recover.

Validate inputs with a Pydantic `args_schema` (see [LangChain Core Building Blocks §9](../01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md#9-pydantic-for-reliable-agent-data)).

## 3. Binding tools: the model requests, your code executes

```python
model_with_tools = model.bind_tools([multiply, word_count])
reply = model_with_tools.invoke("How many words are in: LangChain makes agents simple")
print(reply.content)      # often empty when a tool is requested
print(reply.tool_calls)   # [{'name': 'word_count', 'args': {...}, 'id': ...}]
```

`bind_tools` does **not** run tools. It lets the model return tool requests. If the question needs no tool, `tool_calls` is empty and `content` holds the answer.

## 4. The manual tool-calling loop

```python
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

tools_by_name = {t.name: t for t in tools}
messages = [SystemMessage(content="Use the tools when they fit."),
            HumanMessage(content="What time is it in Mumbai, and what is 98765 times 43210?")]

for step in range(1, 11):                     # step limit
    response = model.invoke(messages)         # model is bound to tools
    messages.append(response)
    if not response.tool_calls:
        print("Final answer:", response.content)
        break
    for call in response.tool_calls:          # may be several (parallel calls)
        tool_message = tools_by_name[call["name"]].invoke(call)
        messages.append(tool_message)         # ToolMessage carries tool_call_id
```

```mermaid
flowchart TD
    A[Messages: system + user] --> B[Model bound to tools]
    B --> C{tool_calls?}
    C -->|yes| D[Run each requested tool]
    D --> E[Append ToolMessage results]
    E --> B
    C -->|no| F[Final answer]
    B -. step limit .-> G[Stop safely]
```

Reference pitfalls:

- In `tool_calling_loop.py`, `step += 1` is placed **after** the loop, so `step` never advances inside it. Harmless there because `step` is only printed, but a loop limit based on it would never trigger.
- `print("|nFianl answer : ")` uses `|n` instead of `\n` — a typo that prints literally.
- Unknown tool names would raise `KeyError`; look up safely.

## 5. `create_agent`: the loop managed for you

```python
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-4o-mini",
    tools=[current_time, multiply],
    system_prompt="You are a helpful assistant. Use the tools when they fit.",
)
result = agent.invoke({"messages": [{"role": "user", "content": "What time is it in Mumbai, and what is 98765 times 43210?"}]})
print(result["messages"][-1].content)

for m in result["messages"]:
    if getattr(m, "tool_calls", None):
        print(type(m).__name__, "asked for", [c["name"] for c in m.tool_calls])
    else:
        print(type(m).__name__, str(m.content)[:70])
```

Inspecting the message list shows the trace: `HumanMessage` → `AIMessage` with tool calls → `ToolMessage` results → final `AIMessage`.

### Multi-tool support agent

`moretool-agent.py` gives an agent four store tools: `order_status`, `check_stock`, `apply_discount`, `delivery_days`. System prompt: *"Use the tools for anything about orders, stock, pricing or delivery. Never guess a number, look it up."* Tools return clear messages for missing data ("No order found with id ..."), which helps the model respond correctly.

## 6. Agent memory with a checkpointer

```python
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(model="openai:gpt-4o-mini", tools=[book_seat],
                     system_prompt="You help learners book a seat.",
                     checkpointer=InMemorySaver())

config = {"configurable": {"thread_id": "vinay"}}
agent.invoke({"messages": [{"role": "user", "content": "My name is vinay"}]}, config=config)
agent.invoke({"messages": [{"role": "user", "content": "Book me a seat A12."}]}, config=config)
```

The same `thread_id` continues one conversation; a different `thread_id` (e.g. `nimish`) starts fresh and does not know the other user's name or seat. `InMemorySaver` is lost on restart — use a persistent checkpointer for production.

## 7. Streaming agent steps

```python
for chunk in agent.stream({"messages": [{"role": "user", "content": question}]}, stream_mode="updates"):
    for node, update in chunk.items():
        for message in update["messages"]:
            if getattr(message, "tool_calls", None):
                print(f"[{node}] wants:", [c["name"] for c in message.tool_calls])
            elif type(message).__name__ == "ToolMessage":
                print(f"[{node}] {message.name} returned:", message.content)
            elif message.content:
                print(f"[{node}] says:", message.content)
```

`stream_mode="updates"` shows each step as it happens — useful for UIs and debugging.

## 8. Structured agent output and safer action tools

`tool-agent-project.py` builds a support agent with `order_status`, `delivery_estimate`, `start_refund` and `escalate`, plus memory.

- `start_refund` uses a Pydantic `RefundInput` (`order_id`, `reason` with `min_length=5`) so bad arguments are rejected.
- The system prompt restricts actions: *"Start a refund only when the customer asks for one. Escalate anything you cannot handle."*
- `response_format=Reply` makes the final result a structured object:

```python
class Reply(BaseModel):
    order_id: str
    intent: Literal["status", "delivery", "refund", "other"]
    message: str
    action_taken: str
    needs_human: bool

reply = result["structured_response"]
print(reply.message, reply.intent, reply.needs_human)
```

Structured output lets the application route, log, or flag cases (`needs_human`) without parsing free text.

## 9. Agent middleware

Middleware hooks into the agent loop without rewriting it.

```mermaid
flowchart LR
    S[Agent state] --> BM[before_model]
    BM --> WM[wrap_model_call<br/>around model]
    WM --> M[Model]
    M --> WM
    WM --> AM[after_model]
    AM --> WT[wrap_tool_call<br/>around each tool]
    WT --> T[Tool]
    T --> WT
    WT --> S
```

| Hook | Runs | Typical uses |
|------|------|--------------|
| `@before_model` | Before each model call | Inspect/trim messages, guardrails, logging |
| `@wrap_model_call` | Around the model call | Change model, prompt or tools for this call; timing |
| `@after_model` | After the model replies | Inspect tool calls, update custom state |
| `@wrap_tool_call` | Around each tool execution | Logging, retries, access checks |
| `@dynamic_prompt` | Builds the system prompt per call | Personalise by user/context |

### Dynamic model routing

```python
@wrap_model_call
def route_model(request, handler):
    question = latest_question(request.messages)
    hard = any(w in question for w in HARD_WORDS) or len(question) > 180
    chosen = STRONG if hard else CHEAP
    return handler(request.override(model=chosen))
```

Easy questions go to a cheaper model; hard ones to a stronger model. Keyword rules are simple but brittle — evaluate routing quality.

### Dynamic tool selection

`pick_tools` offers delivery tools for delivery questions and money tools (`start_refund`, `cancel_order`) for refund/cancel questions. Benefits: fewer irrelevant tools (better choices) and **least privilege** (sensitive tools are not offered when not needed). Risk: keyword matching can hide a tool the user actually needs.

### Dynamic prompt with runtime context

```python
@dataclass
class Customer:
    name: str
    plan: str
    language: str

@dynamic_prompt
def support_prompt(request):
    customer = request.runtime.context
    ...
    return prompt

agent = create_agent(model="gpt-4o-mini", tools=[order_status],
                     middleware=[support_prompt], context_schema=Customer)
agent.invoke(question, context=Customer(name="Asha", plan="premium", language="English"))
```

The same agent answers differently for premium vs free customers and in different languages.

### Built-in middleware

| Middleware | What it does | Key settings |
|------------|--------------|--------------|
| `SummarizationMiddleware` | Summarises older messages when history grows | `trigger=("messages", 6)`, `keep=("messages", 2)` |
| `ToolRetryMiddleware` | Retries failing tools with backoff | `max_retries`, `initial_delay`, `backoff_factor` |
| `PIIMiddleware` | Redacts, masks, or blocks personal data | `strategy="redact" \| "mask" \| "block"`, custom `detector` |

PII example:

```python
agent = create_agent(model="openai:gpt-4o-mini", tools=[], middleware=[
    PIIMiddleware("email", strategy="redact"),
    PIIMiddleware("credit_card", strategy="mask"),
    PIIMiddleware("phone", detector=indian_phone, strategy="redact"),
])
```

With `strategy="block"`, detecting a card number raises `PIIDetectionError`, which the app can catch and turn into a polite warning.

### Custom state

```python
class SupportState(AgentState):
    tool_uses: int
    refund_started: bool

class TrackWork(AgentMiddleware):
    state_schema = SupportState
    def after_model(self, state, runtime):
        calls = getattr(state["messages"][-1], "tool_calls", []) or []
        if not calls:
            return None
        update = {"tool_uses": state.get("tool_uses", 0) + len(calls)}
        if any(c["name"] == "start_refund" for c in calls):
            update["refund_started"] = True
        return update
```

A `@dynamic_prompt` can then read `request.state["tool_uses"]` and tell the model to answer once it has used three tools — a soft budget. After the run, the app can act on `result["refund_started"]` (e.g. notify teams).

## Practice

- [ ] Write two tools and inspect `name`, `description`, `args`.
- [ ] Implement the manual loop with a step limit, then replace it with `create_agent`.
- [ ] Add `InMemorySaver` and test two `thread_id`s.
- [ ] Stream agent steps with `stream_mode="updates"`.
- [ ] Add `response_format` and read `structured_response`.
- [ ] Add middleware for model routing, tool retry, summarisation and PII redaction.

## Interview Questions

1. What does `bind_tools` do, and what does it not do?
2. Describe the tool-calling loop with `ToolMessage`.
3. How does `create_agent` memory isolate conversations?
4. What is agent middleware, and what are its hooks?
5. How can middleware enforce least privilege for tools?
6. How do you redact PII before it reaches the model?

**Next:** [Debugging Scenarios](../08-projects-and-interview/DEBUGGING-SCENARIOS.md)
