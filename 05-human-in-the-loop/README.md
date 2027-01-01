# 05 — Human-in-the-Loop (HITL)

## Core Concepts

Agents that can pause and ask a human for approval before taking sensitive actions (sending email, making a purchase, deleting data, etc.).

LangGraph supports this via:
- `interrupt(...)` called inside a node or tool
- Checkpointer (`InMemorySaver` or `SqliteSaver`) + `thread_id`
- `Command(resume=value)` to continue
- Resume re-runs the interrupted node from the top — put side effects *after* the interrupt

## Patterns Covered in the Course

- Single-node interrupt
- Interrupts across multiple nodes (confirm → style → generate, or cancel)
- **Parallel interrupts** (manager + finance both pause in the same step; answer by interrupt id)
- Interrupt **inside a tool** (approval gate travels with the action, even over MCP)
- Durable checkpoints in SQLite: start today, finish tomorrow. Use `get_state(config).next` to detect pending runs.
- One checkpoint per step (not per invoke)

## Key Source Materials

- Telusko: `Types of Graphs (Part - 2) 31-10-2026`, `Types of Graphs (Part - 3) 01-11-2026`, `Types of Graphs (Part - 4) 07-11-2026` (programs 16–23, 29)
- Original: `1-Humanintheloop.ipynb`

## Interview Questions

1. Why is Human-in-the-Loop important for production agents?
2. How do you implement approval gates in LangGraph?
3. What is the role of checkpoints in HITL systems? Why SQLite over in-memory?
4. What happens when you resume an interrupt? Why must side effects come after it?
5. How do you handle two interrupts that fire in the same step?
6. Can an interrupt live inside a tool? When is that useful?

## Must-Do

Add an approval interrupt to a sensitive tool, then make the same graph survive a process restart using SqliteSaver and a thread_id.

## Related

- Approval gates belong on sensitive tools — see the [`run_command` safety warning](../03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md#3-lessons-and-pitfalls-from-the-reference) and the [tool safety checklist](../08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md#6-tool-safety-checklist).

- LangChain middleware approval: [`HumanInTheLoopMiddleware` pause and resume](../03-react-and-tool-calling/LANGCHAIN-AGENTS-REACT-TO-DEEP-AGENTS.md#human-in-the-loop-approval) (`interrupt_on`, `version="v2"`, `Command(resume=...)`, same `thread_id`).

---

## Bootcamp Round 3: HITL State, Time Travel & Streaming

- [HITL-STATE-TIME-TRAVEL-AND-STREAMING.md](HITL-STATE-TIME-TRAVEL-AND-STREAMING.md) — `interrupt_before` breakpoints, `get_state`/`get_state_history`, `update_state` with `as_node`, time-travel replay, and `stream`/`astream`/`astream_events` modes.

## Runnable example
- [examples/14_hitl_sqlite.py](examples/14_hitl_sqlite.py) — interrupt + durable SqliteSaver

## Check Your Understanding

Answer each question before opening the suggested answer.

**1. An approval node generates a request ID with a random value before calling `interrupt()`, then shows a different ID after the reviewer answers. Why?**

<details>
<summary>Show answer</summary>

On resume, LangGraph reruns the interrupted node from its beginning, so the random value is generated again. Create the ID in an earlier node and store it in state, and keep the approval node focused on `interrupt()`. Put side effects after the interrupt or in a later node, and make them idempotent.

</details>

**2. Several app processes will serve approvals that may arrive days later. Which checkpointer would you choose for local testing and for that deployment?**

<details>
<summary>Show answer</summary>

`InMemorySaver` is fine for quick tests but loses paused runs on restart. `SqliteSaver` is suitable for a local, single-process app. Use `PostgresSaver` (or `AsyncPostgresSaver` in an async server) so multiple workers share durable checkpoints. See [checkpointers](../02-langgraph-basics/LANGGRAPH-MECHANICS-SEND-SUBGRAPHS-CHECKPOINTS-STREAMING.md#6-checkpointers-in-memory-sqlite-postgres).

</details>

**3. You want every run to stop before the tools node while debugging. In production, only refunds above a limit should need approval. Would you use the same mechanism?**

<details>
<summary>Show answer</summary>

A static `interrupt_before=["tools"]` breakpoint is useful for debugging or any point that must always pause; continue it with `None` on the same thread. Use a conditional `interrupt()` inside the relevant node when the pause depends on the request, and continue with `Command(resume=value)`.

</details>

**4. A reviewer corrects a paused message with `update_state`, but the original message is still in the conversation. Another developer changes state and the graph then follows an unexpected branch. What should they check?**

<details>
<summary>Show answer</summary>

With `add_messages`, a new message is appended; to replace an existing message, send the corrected message with the same message ID. Plain fields without a reducer are overwritten. Check `as_node`: it records the update as coming from a particular node and affects which edges run next.

</details>

**5. You replay an earlier checkpoint to debug a run that already sent a customer email. Does time travel undo that email?**

<details>
<summary>Show answer</summary>

No. Time travel restores graph state, not external systems, and replaying later nodes can send the email again. Make side-effecting tools idempotent or block them during debugging replays, and require fresh approval if the new path changes the action.

</details>

More practice: [Production and advanced interview questions](../08-projects-and-interview/INTERVIEW-QUESTIONS.md#production--advanced) · [HITL state and workflows, Part G](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-g--bootcamp-evaluation-hitl-state-workflows-vector-stores--agent-harness-questions).
