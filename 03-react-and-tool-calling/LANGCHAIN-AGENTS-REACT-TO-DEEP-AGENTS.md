# LangChain Agents: From Prompt-Based ReAct to `create_agent`, HITL Middleware and Deep Agents

> Source: [sourangshupal/genai-langchain-tutorials](https://github.com/sourangshupal/genai-langchain-tutorials) — `06_AI_Agents_with_LangChain.ipynb`. Complements [LangChain Tools, `create_agent` & Middleware](LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md) and [Deep Agents](../reference/concepts/deep-agents.md).

An **agent = model + tools + harness**. The model decides which tool to use, tools do the work, and the harness runs the loop, tracks state and applies controls.

## 1. How LangChain agents evolved

| Era | API | Status | Weakness / note |
|-----|-----|--------|-----------------|
| Early | `initialize_agent`, `AgentExecutor`, `create_react_agent` (prompt-based) | Legacy (`langchain_classic`) | Parses **text** output (Thought/Action); fragile parsing, wasted tokens, unvalidated arguments |
| LangGraph prebuilt | `langgraph.prebuilt.create_react_agent` | Deprecated in favour of `create_agent` | Graph-based tool loop |
| LangChain 1.0+ | `langchain.agents.create_agent` | **Current standard** | Native tool calling, middleware, structured output, checkpointers |
| Long tasks | `deepagents.create_deep_agent` | Harness on top | Adds planning, virtual filesystem, subagents |

Why prompt-based ReAct is fragile: the model must format its action as text that code parses. Small format deviations break the parser, every step repeats instructions in the prompt, and arguments are not schema-validated. Native tool calling returns structured `tool_calls`, so the harness knows the tool name and arguments.

## 2. Tools for a store assistant

The notebook builds three tools: `calculator`, `get_current_datetime`, and `lookup_product` (searches `sample_data/products.csv` by keyword).

```python
from langchain_core.tools import tool

@tool
def lookup_product(query: str) -> str:
    """Search the store product catalog by product name, category, or keyword.
    Use whenever the user asks about products, prices, stock, or budget."""
    ...  # read CSV, match words, format matching rows
```

The docstring is what the model reads to decide **when** to call the tool.

### Pitfall: the `eval`-based calculator

The reference calculator restricts the expression to the character set `0123456789+-*/(). ` and then calls `eval(expression)`. The allow-list stops names from being injected, which makes it acceptable for a demo, but `eval` is still a poor habit for agent tools: the input comes from a model that may be influenced by user or retrieved text, and the expression can still be very long or expensive. A safer tool parses the expression and evaluates only arithmetic nodes:

```python
import ast, operator

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.USub: operator.neg}

def safe_eval(expr: str):
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            op = OPS[type(node.op)]
            return op(ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            op = OPS[type(node.op)]
            return op(ev(node.operand))
        raise ValueError("unsupported expression")
    return ev(ast.parse(expr, mode="eval"))
```

## 3. Inspecting the agent trace

`create_agent` returns a state dict with `messages`. The trace typically shows: `HumanMessage` → `AIMessage` with `tool_calls` → `ToolMessage` with the result → final `AIMessage`. Printing the trace is the fastest way to debug why an agent chose (or skipped) a tool.

## 4. Structured output and memory

```python
class ResearchBrief(BaseModel):
    topic: str = Field(description="The topic researched")
    summary: str = Field(description="2-3 sentence summary of the findings")
    key_facts: list[str] = Field(description="3-5 key facts discovered")
    source: str = Field(description="Where the information came from")

research_agent = create_agent(
    model=llm,
    tools=[search_kb],
    response_format=ResearchBrief,
    checkpointer=InMemorySaver(),
)
result = research_agent.invoke({"messages": [("user", "Research LLM history.")]}, config)
brief = result["structured_response"]   # a validated ResearchBrief
```

- `response_format` returns the validated object under `structured_response`, so downstream code gets typed data instead of free text.
- By default an agent is **stateless** between `invoke` calls. Add a `checkpointer` and pass `{"configurable": {"thread_id": ...}}` to keep conversation memory per thread. Reusing a thread id continues the same conversation; a new id starts fresh.
- The capstone research assistant combines a `search_kb` tool, `response_format=ResearchBrief`, and memory on the same thread.

## 5. Middleware: the agent control panel

Middleware hooks into points of the agent loop (before/after model calls, before/after tools).

| Middleware | What it does |
|------------|--------------|
| `HumanInTheLoopMiddleware` | Pause before selected tools for approval |
| `SummarizationMiddleware` | Compact long histories |
| `TodoListMiddleware` | Give the agent a persistent todo tool |
| `PIIMiddleware` | Redact or block personal data |
| `ModelFallbackMiddleware` | Fall back to another model on failure |
| `ModelRetryMiddleware` / `ToolRetryMiddleware` | Retry transient failures |
| `ModelCallLimitMiddleware` / `ToolCallLimitMiddleware` | Cap calls to control cost and loops |
| `LLMToolSelectorMiddleware` | Pre-select relevant tools from a large set |
| `ShellToolMiddleware` | Provide a shell tool (use with care) |

Custom middleware can subclass `AgentMiddleware`.

### Human-in-the-loop approval

```python
hitl_agent = create_agent(
    model=llm,
    tools=[send_notification],
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"send_notification": True})],
    checkpointer=InMemorySaver(),   # required: the pause must be saved to resume
)
cfg = {"configurable": {"thread_id": "hitl-demo"}}
paused = hitl_agent.invoke({"messages": [("user", "Notify the manager.")]}, cfg, version="v2")
if paused.interrupts:
    resumed = hitl_agent.invoke(
        Command(resume={"decisions": [{"type": "approve"}]}), cfg, version="v2"
    )
```

- The agent **pauses before** the gated tool; with `version="v2"` the interrupt is on `result.interrupts` and the output on `result.value`.
- Resume with the **same thread id**; otherwise there is no saved state to continue.
- Decisions can approve, edit or reject the action. A real app shows this to a person in a UI.

See also [Human-in-the-Loop](../05-human-in-the-loop/README.md).

### Summarization

```python
SummarizationMiddleware(model=llm, trigger=("messages", 8), keep=("messages", 4))
```

When history exceeds 8 messages, older messages are summarized while the 4 most recent are kept. Trade-off: fewer tokens and longer conversations, but summaries can lose details.

## 6. Streaming agent progress

`stream_mode="messages"` streams message chunks, so a UI can show tokens and tool activity as they happen instead of waiting for the final answer.

## 7. Agent architectures compared

| Architecture | How it works | Best for |
|--------------|--------------|----------|
| ReAct (prompt-based) | Model writes Thought/Action text; harness parses | Learning fundamentals |
| Tool-calling loop | Model emits structured tool calls | Default for modern models |
| Plan-and-execute | Planner writes steps first; executor follows | Long, predictable tasks |
| Conversational | Tool calling + memory | Multi-turn assistants |
| Structured-output | Loop ends in a validated schema | Feeding software |
| Deep agent | Tool calling + planning + filesystem + subagents | Long, open-ended work |
| Supervisor / multi-agent | Coordinator routes to specialists | Separable domains |

## 8. Deep Agents

Some tasks are too long for a flat loop. `deepagents` keeps the same loop and adds:

1. **Planning** — a `write_todos` tool to break work into steps and track progress.
2. **Virtual filesystem** — `write_file`, `read_file`, `ls` so intermediate results stay out of the main context.
3. **Subagents** — a `task` tool delegates subtasks to worker agents with isolated context.
4. **Context management** — summarization and offloading.

```mermaid
flowchart TD
    U[User task] --> A[Deep agent loop]
    A --> P[write_todos planning]
    A --> FS[Virtual filesystem]
    A --> S[Subagents via task tool]
    A --> T[User tools]
    P --> A
    S --> A
    FS --> A
    T --> A
    A --> O[Final answer]
```

**Start with `create_agent`.** It is simpler, cheaper and easier to debug. Use a deep agent when tasks are long, open-ended and benefit from planning, file offloading or delegation. Use LangGraph directly when you need custom control flow.

## Practice

- [ ] Build the store assistant with three tools and print the message trace.
- [ ] Replace the `eval` calculator with the AST-based one.
- [ ] Add `response_format` and return a validated `ResearchBrief`.
- [ ] Add HITL middleware, pause, approve, and resume on the same thread.
- [ ] Add summarization and observe message counts.

## Interview Questions

1. What is weak about prompt-based ReAct compared with native tool calling?
2. Why does `HumanInTheLoopMiddleware` require a checkpointer?
3. Where is structured output returned by `create_agent`?
4. When would you choose a deep agent over `create_agent`?
5. Why is `eval` risky inside an agent tool, even with a character allow-list?

**Next:** [Debugging Scenarios & Interview Q&A](../08-projects-and-interview/DEBUGGING-SCENARIOS.md)
