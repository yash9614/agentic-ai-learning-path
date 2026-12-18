# A2A Protocol and MCP Interoperability

**Agent-to-Agent (A2A)** is the open standard for agents to discover, delegate tasks to, and receive results from other independent agents. It complements **MCP** (Model Context Protocol), which connects an agent to tools and data.

Source context: Telusko course curriculum (M7 — MCP & A2A Interoperability). A2A was launched by Google in April 2025 and is now hosted by the Linux Foundation under the Agentic AI Foundation (same home as MCP).

## MCP vs A2A at a Glance

| Aspect | MCP | A2A |
|--------|-----|-----|
| Connects | Agent → tools / data / resources | Agent → other agent |
| Other side | Deterministic tool with fixed schema | Autonomous agent that plans its own steps |
| Discovery | Server returns tool list / resources | Agent Card at `/.well-known/agent-card.json` |
| Call style | Usually request/response (or short stream) | Long-running task with status updates, artifacts |
| Typical use | “Search the database”, “get weather” | “Research this topic and write a report”, “check fraud on this claim” |

Agents commonly use **both**: MCP for their own tools, A2A to hand work to specialist agents run by other teams or vendors.

## Core A2A Concepts

### Agent Card
A JSON document published by an agent that describes:
- Identity (name, description, version)
- Skills / capabilities it can perform
- Supported interfaces / bindings
- Authentication requirements
- Optional digital signature for verification

Clients fetch the card before sending a task.

### Task Lifecycle
1. **Discovery** — read Agent Card
2. **Submit** — send a message / task with credentials
3. **Working** — remote agent processes; may emit status updates (poll, stream, or webhook)
4. **Terminal states** — Completed, Failed, Canceled, Rejected, or Input-required / Auth-required
5. **Artifacts** — structured results returned to the caller

### Transport Bindings
The same logical operations can be carried over:
- JSON-RPC
- gRPC
- HTTP + JSON (REST)

Agents negotiate or declare which binding they support.

## Practical Patterns (Google ADK style)

- `to_a2a(agent)` — wrap an agent so it becomes an A2A server and auto-generates its Agent Card.
- `RemoteA2aAgent(card_url)` — treat a remote A2A agent as a tool inside your orchestrator.
- Combine with `McpToolset` so a specialist agent uses MCP tools while still being callable over A2A.

Example mental model:
```
User → Orchestrator Agent
         ├─ local weather sub-agent (in-process)
         ├─ RemoteA2aAgent(currency_agent) ── A2A ── currency_agent
         │                                      └─ MCP ── exchange-rate tool server
         └─ MCP tools of its own
```

## Why It Matters

- Enables multi-vendor, multi-framework agent ecosystems without forcing everyone onto the same runtime.
- Keeps agents opaque: you delegate an outcome, not the internal plan or memory.
- Pairs cleanly with MCP for the tool layer.

## Interview Angles

- When would you use A2A instead of (or in addition to) a LangGraph supervisor / CrewAI hierarchical crew?
- How do you secure the Agent Card and the credentials used for A2A calls?
- What happens if the remote agent requires additional input mid-task?

Related guides: [MCP Server, Client & Support App](MCP-SERVER-CLIENT-AND-SUPPORT-APP.md), [CrewAI Crews & Flows](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md), [Agent Security & Reliability](../06-workflows-and-routing/AGENT-SECURITY-AND-RELIABILITY.md).
