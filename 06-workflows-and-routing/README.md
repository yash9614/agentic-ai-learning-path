# 06 — Workflows and Routing

## Core Concepts

Not everything needs full autonomy. Many production systems are **workflows** (predefined paths) with occasional agentic decisions.

**Routing** lets the system choose the right path:
- Vector store vs web search
- Different specialized agents
- Different tools based on intent

## Classic Workflow Patterns (from d-hackmt/langgraph-life)

- **Prompt chaining** — sequential nodes, each improving the previous output
- **Parallelization** — fan-out independent tasks, then join
- **Routing** — classifier node sends to specialized workers
- **Orchestrator-worker** — central orchestrator delegates to specialist subgraphs or tools
- **Evaluator-optimizer** — generate → critique → refine loop (with retry cap)

## Advanced Patterns (Telusko + sourangshupal)

- **Subgraphs**: Compose workflows by embedding one graph inside another. State is mapped explicitly when used as a node.
- **Parallel subgraphs** and output schemas.
- **Dynamic nodes and conditional edges**: Decide structure at runtime.
- **Commands**: `Command(update=..., goto=...)` for explicit control.
- **Send / map-reduce**: Fan-out work dynamically, then reduce.
- Graph as a tool: wrap a compiled workflow so an agent can invoke it.
- Multi-agent systems (supervisor or peer) — see sourangshupal notebook 09 and Telusko `Agents in Langgraph 21-11-2026` (programs 17–21: supervisor, handoffs, orchestrator-workers, deep agent).
- Final Project: Head Chef supervisor that routes to recipe (RAG), nutrition (MCP), and grocery (store) agents with per-user isolation.

## Key Source Materials

- Telusko: `Advance LangGraph 14-11-2026` and `(part - 2) 15-11-2026` (programs 24–42, agents project)
- Telusko: `Agents in Langgraph 21-11-2026/agents` (supervisor, handoffs, deep agent)
- Telusko: `Agentic AI Final Project 22-11-2026` (full multi-agent + RAG + MCP system)
- [d-hackmt/langgraph-life](https://github.com/d-hackmt/langgraph-life) folder `04-workflows`
- [sourangshupal/langraph-tutorials](https://github.com/sourangshupal/langraph-tutorials) notebooks 06, 08, 09
- See also `reference/EXTERNAL-LANGGRAPH-TUTORIALS.md`

## Interview Questions

1. Difference between a workflow and a fully autonomous agent?
2. How do you implement intent-based routing?
3. When would you prefer a router over a ReAct agent?
4. Explain how state flows when a subgraph is attached as a node vs invoked.
5. What is the difference between a static conditional edge and a dynamic one?
6. How would you implement a map-reduce style fan-out in LangGraph?
7. Walk through an orchestrator-worker pattern. When is it better than a pure ReAct loop?
8. How does an evaluator-optimizer loop differ from a simple retry?
9. How does a multi-agent supervisor (e.g. Head Chef) differ from peer handoffs?
10. How do you isolate specialist agents so they only see the request text and their own tools?

## Must-Do

Build a parent graph that invokes a subgraph (or uses it as a node) for one step, then add a dynamic conditional edge based on state. Implement at least one classic pattern (orchestrator-worker or evaluator-optimizer). Optionally study the Meal Planner Final Project for a production-style supervisor.

## New: Memory Agents, Voice Agents & Session State

[MEMORY-VOICE-DATA-AGENTS.md](MEMORY-VOICE-DATA-AGENTS.md) — mem0 long-term memory loop (Qdrant + optional Neo4j) and per-user isolation, short-term memory strategies, session isolation in Chainlit/Telegram/FastAPI apps, voice agent pipeline (STT → agent/tools → TTS), and local model backends with Ollama + FastAPI.

## New: CrewAI Crews & Flows

[CREWAI-CREWS-AND-FLOWS.md](CREWAI-CREWS-AND-FLOWS.md) — agents, tasks, crews, sequential vs hierarchical processes, tools, guardrails and structured output, memory and knowledge sources, Flows (`@start`, `@listen`, `@router`, `and_`/`or_`, HITL, `@persist`), and the full-stack CrewAI support project.

The guide now also covers `@CrewBase` + YAML project structure, task context and async tasks, guardrail retries and run limits, `@persist` resume vs fork, conversational flows (`@human_feedback` vs `handle_turn()`), knowledge vs memory vs RAG tools, tracing and cost, failure modes, and a CrewAI Flow vs LangGraph comparison. Runnable demo: [examples/crewai-support-triage](../examples/crewai-support-triage/README.md).

---

## Telusko Advanced LangGraph & Capstone Guide

- [LANGGRAPH-ADVANCED-AND-FINAL-PROJECT.md](LANGGRAPH-ADVANCED-AND-FINAL-PROJECT.md) — 21 progressive LangGraph agent scripts (streaming modes, HITL, supervisor, handoffs, orchestrator-workers, deep agent) + full-stack Meal Planner Kitchen Team capstone (supervisor + pgvector RAG + MCP + Postgres memory).

---

## Bootcamp Guardrails, LLM Gateway & Production Blueprints

- [GUARDRAILS-LLM-GATEWAY-AND-BOOTCAMP-APPS.md](GUARDRAILS-LLM-GATEWAY-AND-BOOTCAMP-APPS.md) — Layered deterministic + model-based guardrails (`PIIMiddleware`, `ContentFilterMiddleware`), LiteLLM Gateway (unified API, complexity routing, automatic fallback chains, centralized PII & observability), and modular LangGraph app layouts (`bloggeneration/`, `3-Debugging/`, `endtoendproject/`, `ainewsagentic/`).

---

## Bootcamp Round 3: Workflow Patterns, Claude Code Agents & Tool Serving

- [WORKFLOW-PATTERNS-CLAUDE-CODE-AND-TOOL-SERVING.md](WORKFLOW-PATTERNS-CLAUDE-CODE-AND-TOOL-SERVING.md) — prompt chaining, parallelization, routing, orchestrator-worker (`Send` + reducer) and evaluator-optimizer walkthroughs; Claude Code harness (`CLAUDE.md`, skills, subagents, hooks, plugins, agent teams); PageIndex as agent tools; MCP multi-transport client; LangServe.

**Worked patterns:** [CREWAI-CORE-PATTERNS-WORKED.md](CREWAI-CORE-PATTERNS-WORKED.md) (merged into [CREWAI-CREWS-AND-FLOWS.md](CREWAI-CREWS-AND-FLOWS.md))

---

## Industry Practice: Production Approvals & Deterministic Business Rules

- [PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md](PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md) — from the full-stack CrewAI support project: LLM recommends, deterministic rules decide, asynchronous human approval for refunds; structured outputs and guardrails, customer-scoped tools, row locks (`SELECT ... FOR UPDATE`), re-validation at approval time, `MANUAL_REVIEW`, ticket state machine, failure handling, and production hardening (admin auth, background workers, idempotency, audit).

---

## Industry Practice: LLM Observability, Tracing & Monitoring

- [LLM-OBSERVABILITY-TRACING-AND-MONITORING.md](LLM-OBSERVABILITY-TRACING-AND-MONITORING.md) — distilled from the LangSmith half of Telusko Part 34: why LLM apps need tracing, project/trace/run, cost multipliers, monitoring dashboards, P50 vs P99, alerts, playground and evaluators, trace privacy and redaction, production practices, and Langfuse / Phoenix / OpenTelemetry alternatives. Interview questions: [Part J](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-j--llm-observability-tracing--monitoring-and-mcp--a2a-integration-debugging).

---

## Runnable Examples & Code Labs

- [examples/production-patterns/](../examples/production-patterns/README.md) — deterministic refund rules with locked idempotent approvals, LangGraph `interrupt()` approval, LangSmith-traced RAG with custom evaluators, LiteLLM fallback chain. Code labs: [Production Approvals section 10](PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md#10-code-lab-deterministic-rules-idempotent-requests-and-locked-approvals), [LLM Observability section 11](LLM-OBSERVABILITY-TRACING-AND-MONITORING.md#11-code-lab-tracing-and-evaluating-a-rag-pipeline). Interview prep: [Part K](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-k--code-reading-production-patterns--system-design-code-labs-for-mcp-a2a-approvals-hitl--observability).

---

## OpenAI Agents SDK

- [OPENAI-AGENTS-SDK.md](OPENAI-AGENTS-SDK.md) — Agent, Runner, function tools, handoffs vs agents-as-tools, input/output/tool guardrails, sessions, tracing, and running open-weight models through Groq or local Hugging Face endpoints. Example: [examples/review-gaps/openai_agents_sdk_groq.py](../examples/review-gaps/openai_agents_sdk_groq.py).
- CrewAI with Groq: see [section 9 of CREWAI-CREWS-AND-FLOWS.md](CREWAI-CREWS-AND-FLOWS.md#9-groq--open-weight-llm-configuration-and-a-runnable-example).

## LangSmith (canonical guide)

- [LLM Observability section 14](LLM-OBSERVABILITY-TRACING-AND-MONITORING.md#14-langsmith-in-practice-the-canonical-rag-demo-datasets-experiments-studio) — setup, `@traceable`, trace/run tree, datasets, experiments, `client.evaluate`, P50 vs P99, privacy, Studio via `langgraph dev`. Demo: [examples/langsmith-rag-eval](../examples/langsmith-rag-eval/README.md).

## Check Your Understanding

Answer each question before opening the suggested answer.

**1. Three independent checks (fraud, inventory and delivery) can run on every ticket, but a final decision needs all three results. Which workflow pattern would you use, and how would it change if only one of several departments must handle the ticket?**

<details>
<summary>Show answer</summary>

Run the three checks in parallel and join their results with reducers to reduce latency. If exactly one department should handle the ticket, use routing so only that path runs. Give routing a fallback for uncertain or unknown intents.

</details>

**2. A reviewer sees a refund amount suggested by an LLM and approves it an hour later. Meanwhile, the order has been refunded elsewhere. What must happen before issuing the refund?**

<details>
<summary>Show answer</summary>

Re-check the deterministic business rules and the current order state at approval time, and use locking and idempotency so two concurrent approvals cannot both issue a refund. The LLM's suggestion is only a recommendation. See [production approvals](PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md).

</details>

**3. A restored CrewAI flow with `@persist` sends the same notification again. You only wanted to continue where it stopped. What happened?**

<details>
<summary>Show answer</summary>

In the version tested in this repo, restoring a persisted flow still starts again from `@start` with the restored state. Make steps with side effects idempotent, for example by recording that the notification was sent. Use `restore_from_state_id` for a separate fork that leaves the original history unchanged; passing the old `id` in `inputs` to resume is deprecated. See [CrewAI persistence](CREWAI-CREWS-AND-FLOWS.md#persist-resume-vs-new-run-fork).

</details>

**4. You need a quick prototype with a researcher, a writer and an editor, each defined by role. Another project needs custom paused approvals and precise control over parallel branches. Which framework would you pick for each?**

<details>
<summary>Show answer</summary>

CrewAI fits the role-based prototype because agents, tasks and crews are high-level abstractions. LangGraph fits the second project because it gives explicit control over state, branches, checkpoints and interrupts. Both can express more than one pattern, so compare them against the specific control and maintenance needs.

</details>

**5. A specialist agent should answer a user directly for the rest of the conversation. In another case, a central assistant needs a short research result and should keep control. Would you use a handoff or an agent-as-a-tool?**

<details>
<summary>Show answer</summary>

Use a handoff when the specialist should take over the conversation. Use an agent-as-a-tool, or a supervisor that calls a worker, when the caller should receive the result and remain in control. In both cases, limit the context and tools exposed to each specialist.

</details>

More practice: [Multi-agent and frameworks](../08-projects-and-interview/INTERVIEW-QUESTIONS.md#multi-agent--frameworks) · [CrewAI, Part N](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-n--crewai-crews-flows--langgraph-comparison) · [Long-term memory checks](MEMORY-VOICE-DATA-AGENTS.md#check-your-understanding).
