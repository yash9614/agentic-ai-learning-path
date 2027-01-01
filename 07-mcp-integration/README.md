# 07 — MCP Integration with LangGraph

## Core Concepts

**Model Context Protocol (MCP)** is a standard way for agents to discover and call tools provided by external servers.

Benefits:
- Tools live outside the agent process
- Standardized interface
- Easier to share tools across agents and clients

Transports: stdio, streamable HTTP (SSE).

## Industrial Practices (Start Here for Production)

**[MCP-INDUSTRIAL-PRACTICES.md](MCP-INDUSTRIAL-PRACTICES.md)** — Coding standards, security, error handling, transports, multi-server clients, and a production checklist.

Covers:
- Pydantic-validated tool inputs
- Business rules in code (not only prompts)
- Authentication and least privilege
- Clear error returns and safe logging
- LangChain multi-server client pattern
- Interview points

## Course Mapping (Telusko)

- `MCP (Part - 2) 13-09-2026`
- `MCP (Part -3) 19-09-2026`
- `MCP (Part - 4) 20-09-2026`
- `Building a Support App with MCP 11-10-2026`

These cover FastMCP servers/clients, streamable HTTP, and a full support-app example.

## Materials in This Ecosystem

- Folder `mcplanggraph` in the original agentic dump
- Full projects: [MCP_PROJECTS_oo3](https://github.com/yash9614/MCP_PROJECTS_oo3)  
  Contains servers, clients, SSE transport, multi-server support, LangChain MCP adapters, etc.

## Interview Questions

1. What is MCP and why does it matter for agents?
2. How does an agent discover tools from an MCP server?
3. Difference between embedding tools directly vs exposing them via MCP?
4. What transports does MCP support (stdio, streamable HTTP)?
5. How would you put an approval interrupt inside a tool that is served over MCP?
6. How do you secure a remote MCP server?
7. Why use Pydantic models for tool inputs?

## Must-Do

Connect a LangGraph agent to at least one MCP server and call its tools. Optionally expose one of your own tools via FastMCP following the industrial practices guide.

## Related

- Tool design and safety basics that also apply to MCP tools: [From-Scratch Tool Agent](../03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md) · [Tool safety checklist](../08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md#6-tool-safety-checklist)

---

## Telusko MCP Server, Client & Support App Guide

- [MCP-SERVER-CLIENT-AND-SUPPORT-APP.md](MCP-SERVER-CLIENT-AND-SUPPORT-APP.md) — Progressive FastMCP patterns (`stdio` vs Streamable HTTP, sessions, notifications, tool-to-tool, error handling, auth, GitHub MCP) + full-stack Support App with server-side role-based tool permissions and Groq drop-in client.

## Telusko MCP & A2A Sessions (19–20 Dec 2026): Resources, Subscriptions & A2A Security

- [MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md](MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md) — MCP tools vs resources vs resource templates vs prompts (who controls each), resource subscriptions and `notifications/resources/updated` with multi-replica pitfalls, three agents over A2A (LangGraph + CrewAI servers behind one protocol), A2A API-key authentication with hashed keys, public Agent Card, per-skill scopes, 401 vs `REJECTED`, production hardening, and Groq open-weight swap.

## Full Session Notes (Telusko Parts 33 & 34)

Detailed original session notes (19–20 Dec 2026):

- [notes/TELUSKO-Part-33-MCP-Prompts-Resources-Subscriptions-A2A.md](notes/TELUSKO-Part-33-MCP-Prompts-Resources-Subscriptions-A2A.md) — Complete notes on MCP prompts, resources, resource templates, subscriptions with server notifications, and the A2A protocol (agent card, AgentExecutor, multi-framework agents).
- [notes/TELUSKO-Part-34-A2A-Auth-and-LangSmith.md](notes/TELUSKO-Part-34-A2A-Auth-and-LangSmith.md) — Complete notes on A2A authentication & authorization (API keys, scopes, public agent card), plus LangSmith observability (tracing, monitoring, playground, evaluators).

These complement the distilled industry guide above.

## Integration Debugging: MCP Client Pitfalls & A2A Task Events (Telusko Parts 33 & 34 Notes)

- [MCP-A2A-INTEGRATION-DEBUGGING-AND-CLIENT-PITFALLS.md](MCP-A2A-INTEGRATION-DEBUGGING-AND-CLIENT-PITFALLS.md) — distilled debugging knowledge from the full Part 33 & 34 notes: project naming trap, client discovery asymmetries (sessions for listing prompts and templates), subscription symptom → cause table, capabilities vs skills, executor contract, A2A event stream handling, orchestrator grounding instruction, auth edge cases, reviewer-model diversity, and a consolidated error table. Observability: [LLM Observability](../06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md).

## Runnable Examples & Code Labs

- [examples/production-patterns/](../examples/production-patterns/README.md) — runnable MCP notes server/client with subscriptions and A2A hotel agent with API-key auth and per-skill scopes. Code labs: [MCP guide section 9](MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md#9-code-lab-runnable-examples), [debugging guide section 11](MCP-A2A-INTEGRATION-DEBUGGING-AND-CLIENT-PITFALLS.md#11-code-lab-robust-event-handling-and-orchestrator-grounding). Interview prep: [Part K](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-k--code-reading-production-patterns--system-design-code-labs-for-mcp-a2a-approvals-hitl--observability).

## Course Code (Sessions 33–34)

- [examples/course-mcp-project](../examples/course-mcp-project/README.md) and [examples/course-a2a-project](../examples/course-a2a-project/README.md), [examples/course-a2a-auth-project](../examples/course-a2a-auth-project/README.md) — trimmed, pinned, runnable course projects with offline tests.
- [MCP guide section 12](MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md#12-course-code-transports-and-the-mcp-features-the-session-did-not-cover) — primitives and subscription diagrams, low-level server for subscriptions, stdio vs Streamable HTTP, sampling, roots, elicitation, OAuth authorization.
- [A2A and MCP interoperability](A2A-AND-MCP-INTEROPERABILITY.md) — A2A guide based on sessions 33–34, with trade-offs and diagrams.

## Check Your Understanding

Answer each question before opening the suggested answer.

**1. A local MCP server worked until you added `print("starting")` for debugging. The same server now needs to be shared by several remote agents. What would you change?**

<details>
<summary>Show answer</summary>

With stdio, stdout carries protocol messages, so write logs to stderr. For a shared remote server, use Streamable HTTP and add authentication, authorization and rate limits. In the pinned `mcp==1.30.0` SDK, `mcp.server.fastmcp.FastMCP` can run with `run(transport="stdio")` or `run(transport="streamable-http")`.

</details>

**2. You need to expose a read-only policy document, a reusable template the user selects, and an action that cancels an order. Which MCP primitive fits each?**

<details>
<summary>Show answer</summary>

Expose the document as a resource (or a resource template if it takes an ID), because the host application chooses what context to read. Expose the template as a prompt, which the user selects. Expose cancellation as a tool, which the model can call, and require approval for that side effect.

</details>

**3. A refund tool receives a valid order ID and a positive amount, so Pydantic validation passes. Can the server execute it without further checks?**

<details>
<summary>Show answer</summary>

No. Validation only checks the shape of the input. The server must still verify the caller's identity, that the caller may access that order, and the business limits. For actions that change data, return a pending request or require approval, and use an idempotency key so retries do not repeat the action.

</details>

**4. After scaling an MCP server to two replicas, some clients stop receiving resource-update notifications. Clients connected to the same replica as the writer still receive them. Why?**

<details>
<summary>Show answer</summary>

If subscriptions are stored only in each process, a write on one replica does not notify subscribers on another. Share subscription state or distribute change events through Redis Pub/Sub, PostgreSQL `LISTEN/NOTIFY` or a message broker. Persist the underlying data as well. See [resources and subscriptions](MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md).

</details>

**5. A travel agent built with LangGraph must delegate a booking task to an independent hotel agent built with CrewAI, and it also needs access to a shared order database. Would you use MCP or A2A?**

<details>
<summary>Show answer</summary>

Use MCP to give the agent standardized access to tools and data such as the order database. Use A2A to delegate a task to another autonomous agent that manages its own work. Authenticate the caller and check permissions in both cases. See [A2A and MCP interoperability](A2A-AND-MCP-INTEROPERABILITY.md).

</details>

More practice: [MCP and A2A, Part I](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-i--mcp-prompts-resources--subscriptions-a2a-agents-a2a-authentication--production-approvals) · [MCP and A2A debugging, Part J](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-j--llm-observability-tracing--monitoring-and-mcp--a2a-integration-debugging).
