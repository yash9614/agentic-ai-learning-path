# 03 — ReAct Agents & Tool Calling

## Core Concepts

**ReAct (Reason + Act)**  
The agent reasons about what to do, then acts (calls a tool), then observes the result and reasons again.

**Tool calling**  
The LLM decides which tool to call and with what arguments. The system executes the tool and returns the result.

In LangGraph this is typically a model node (with `bind_tools`) + a `ToolNode` + a conditional edge that loops until the model stops calling tools.

## Amalgamated Guide (Telusko + Sourangshu Pal)

**[LANGCHAIN-TELUSKO-AND-PAL-AMALGAMATED.md](LANGCHAIN-TELUSKO-AND-PAL-AMALGAMATED.md)** — Combined practical notes from both courses.

Highlights:
- Building blocks table (what each source is strongest at)
- Retrieval patterns from Pal (fusion, reranking, query transforms, RAGAS)
- Agent patterns from Telusko (ReAct, LangGraph, interrupts, MCP)
- Practical code snippets
- Prioritized learning order

## Course Coverage

- Basic ReAct loops
- Multiple tools
- Recursion / depth limits
- Graph used as a tool
- Agent with memory (checkpointer)
- Streaming modes (values, debug, checkpoint, tasks, messages)
- Human approval
- Plan-and-execute
- Multi-agent supervisor
- Agent handoffs
- Orchestrator-workers
- Deep agents

## Key Source Materials

- Telusko: `Advance LangGraph (part - 2) 15-11-2026/agents` (programs 1–9)
- Telusko: `Agents in Langgraph 21-11-2026/agents` (programs 1–21, including supervisor, handoffs, deep agent)
- Sourangshu Pal: `genai-langchain-tutorials` (loaders, splitters, embeddings, vector stores, fusion retrieval, reranking, query transforms, RAGAS)
- Original dump: `7-ReActAgents.ipynb`, `6-chatbotswithmultipletools.ipynb`

## Interview Questions

1. Walk me through a ReAct agent loop.
2. How does tool calling work under the hood in LangChain/LangGraph?
3. How do you prevent infinite tool-calling loops?
4. What is the difference between a tool and a chain?
5. How would you add a new tool to an existing agent?
6. How do you stream intermediate steps or final tokens from an agent?
7. Difference between an agent that has its own checkpointer vs one that is stateless?
8. What is a multi-agent supervisor pattern? How do handoffs work?
9. When would you use a deep agent vs a simple ReAct agent?

## Must-Do Project

Build a ReAct agent with at least two tools. Add conditional routing so it stops when done. Optionally add memory, streaming, and a simple supervisor or handoff.

## New: Building a Tool-Calling Agent from Scratch

[FROM-SCRATCH-TOOL-AGENT.md](FROM-SCRATCH-TOOL-AGENT.md) — chain-of-thought steps to START → PLAN → TOOL → OBSERVE → OUTPUT, Pydantic structured steps, tool registry, loop pitfalls (no step limit, unknown tool names, `run_command` shell risk), prompted loop vs native tool calling vs LangGraph, `eval` risk in legacy function calling, and LangChain ReAct agents.

## New: LangChain Tools, `create_agent` & Middleware

[LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md](LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md) — why tools, `@tool` and `args_schema`, `bind_tools`, the manual tool loop, `create_agent`, memory with `thread_id`, streaming steps, structured output, and middleware (hooks, dynamic model/prompt/tools, summarisation, tool retry, PII, custom state).

## New: LangChain Agents — From ReAct to Deep Agents

[LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md](LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md) — agent evolution (legacy `AgentExecutor`/prompt ReAct → `create_agent` → deep agents), store-assistant tools, the `eval` calculator pitfall and an AST-based alternative, trace inspection, structured output with `structured_response`, memory with checkpointers, HITL and summarization middleware, streaming, agent architectures, and Deep Agents planning/filesystem/subagents (Sourangshu Pal tutorials).

**LangChain tutorials extract:** [LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md](LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md)

## Runnable Examples

- [examples/01_manual_tool_loop.py](examples/01_manual_tool_loop.py) — Manual tool-calling loop (the pattern LangGraph formalizes)

## Check Your Understanding

Answer each question before opening the suggested answer.

**1. A model calls `lookup_orders`, but your registry only contains `lookup_order`. Should the agent crash, or silently invent an answer?**

<details>
<summary>Show answer</summary>

Neither. Look up the tool safely and return an error observation listing the valid tools, so the model can correct itself. Cap the number of steps in case it repeats the mistake. See [the from-scratch agent](FROM-SCRATCH-TOOL-AGENT.md#3-lessons-and-pitfalls-from-the-reference).

</details>

**2. A search tool and a refund tool both time out occasionally. Would you apply the same automatic retry policy to both?**

<details>
<summary>Show answer</summary>

No. A read-only search can usually be retried a limited number of times with backoff. A refund may already have succeeded before the timeout, so retrying can pay twice. Give write operations an idempotency key, or check the result before retrying, and set timeouts on both. Middleware such as `ToolRetryMiddleware` should be configured for the tools where retries are safe.

</details>

**3. Your team is building a new tool-calling agent. When would you choose `create_agent`, and when would you write a custom LangGraph graph?**

<details>
<summary>Show answer</summary>

Use `create_agent` for the standard model-and-tools loop, adding middleware for concerns such as summarization, retries, personal data or approvals. Write a custom graph when the flow needs specific stages, several branches or tightly controlled state transitions. Older examples using `create_react_agent` or `AgentExecutor` are legacy.

</details>

**4. An agent solves arithmetic with `eval` because the expression comes from the model. Why is it still unsafe if the system prompt says to use only numbers?**

<details>
<summary>Show answer</summary>

The model can produce or be tricked into producing other expressions, and a prompt does not restrict what `eval` executes. Use a calculator that accepts only an allowlist of arithmetic syntax, or a dedicated tool with validated arguments. See [agents from ReAct to deep agents](LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md).

</details>

**5. You switch an agent from a hosted model to a smaller local model. Which behavior would you test before relying on it?**

<details>
<summary>Show answer</summary>

Check that it selects the right tools, produces valid tool arguments, pairs results correctly, and stops when finished. Test with a multi-step task and a failing tool. Smaller models can be less reliable at tool calling and structured output, so compare against the original model on the same tasks.

</details>

More practice: [Tool calling and RAG](../08-projects-and-interview/INTERVIEW-QUESTIONS.md#tool-calling--rag) · [Spot-the-bug agent scenarios](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-b--spot-the-bug-agent-debugging-scenarios).
