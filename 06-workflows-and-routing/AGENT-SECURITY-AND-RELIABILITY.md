# Agent Security and Reliability

Agents that can call tools, hold memory, and talk to other agents introduce new attack surfaces. This guide covers the most important risks and practical defenses, mapped to the **OWASP Top 10 for Agentic Applications (2026)** and the related LLM Top 10.

Source context: Telusko course module M8 (Agent Security & Reliability). Builds on existing middleware (PII, content filters) already covered in the LangChain tools guide.

## OWASP Agentic Top 10 (ASI01–ASI10) — Quick Reference

| ID | Risk | What it means in practice |
|----|------|---------------------------|
| ASI01 | Agent Goal Hijack | Untrusted content (email, doc, webpage, tool result) overrides the agent’s intended goal |
| ASI02 | Tool Misuse & Exploitation | Approved tools are used in harmful ways (exfiltrate data, delete records, trigger payments) |
| ASI03 | Identity & Privilege Abuse | Agent acts with more authority than the user or the agent itself should have |
| ASI04 | Agentic Supply Chain | Compromised MCP server, tool package, or dependency enters the workflow |
| ASI05 | Unexpected Code Execution | Agent runs code outside its intended sandbox |
| ASI06 | Memory & Context Poisoning | Malicious or misleading information is written into long-term memory and affects future decisions |
| ASI07 | Insecure Inter-Agent Communication | Messages between agents are intercepted, altered, or spoofed |
| ASI08 | Cascading Failures | One bad action or error spreads across connected agents and systems |
| ASI09 | Human-Agent Trust Exploitation | Users approve dangerous actions because the agent sounds confident |
| ASI10 | Rogue Agents | Agent drifts from its mission due to prompt, memory, or control failures |

Prompt injection (LLM01) is still the root of many of these. With tools and memory it becomes far more dangerous.

## Core Defenses

### 1. Least Privilege & Tool Boundaries
- Give each tool the minimum permissions it needs.
- Prefer read-only tools when possible.
- Use middleware or wrappers that enforce allow-lists and argument validation before the real call.

### 2. Human-in-the-Loop for High-Impact Actions
- Require explicit approval for irreversible or high-value actions (payments, deletes, external emails, privilege changes).
- LangGraph interrupts and CrewAI HITL patterns already support this.

### 3. Input & Output Guardrails
- Treat all external content (retrieved docs, tool results, user messages, other agents) as untrusted.
- Use content filters, PII redaction (already covered via `PIIMiddleware`), and structured output validation.
- Validate tool arguments with Pydantic schemas before execution.

### 4. Memory Hygiene
- Scope memory per user / session.
- Allow users or admins to inspect and delete memory entries.
- Never write unvalidated tool output or retrieved content directly into long-term memory without checks.

### 5. Observability & Rate Limits
- Trace every tool call and model step (LangSmith or equivalent).
- Cap recursion depth, token budgets, and number of tool calls per turn.
- Alert on anomalous tool usage patterns.

### 6. Supply Chain & Identity
- Pin and review MCP servers and tool packages.
- Use short-lived, scoped credentials for agents.
- Prefer per-agent identity rather than shared high-privilege tokens.

## Practical Checklist Before Shipping an Agent

- [ ] Every tool has a clear, minimal permission boundary
- [ ] High-impact tools require human approval
- [ ] All external content is treated as untrusted
- [ ] Memory is scoped and auditable
- [ ] Recursion / token / cost limits are enforced
- [ ] Full traces are available for debugging and audit
- [ ] Credentials are scoped and rotatable
- [ ] Prompt injection is mitigated by architecture (least privilege), not just filtering

## Interview Angles

- How does prompt injection become tool misuse in an agent?
- Design a defense-in-depth strategy for a support agent that can refund orders.
- What is memory poisoning and how do you prevent it?
- Compare the LLM Top 10 vs the Agentic Top 10.

Related guides: [LangChain Tools, create_agent & Middleware](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md) (middleware section), [A2A & MCP Interoperability](../07-mcp-integration/A2A-AND-MCP-INTEROPERABILITY.md), [Guardrails, LLM Gateway & Bootcamp Apps](GUARDRAILS-LLM-GATEWAY-AND-BOOTCAMP-APPS.md).
