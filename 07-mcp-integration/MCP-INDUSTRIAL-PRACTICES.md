# MCP Industrial Practices & Coding Standards

Practical guidance for building production-grade MCP servers and clients.

Based on patterns from real MCP projects (multi-server clients, SSE transport, LangChain adapters, multi-agent setups) and industry expectations.

---

## 1. Architecture Patterns

### Single-purpose MCP server
Best for most cases. One server owns a coherent set of tools (e.g. order tools, weather tools, document tools).

### Multi-server client
One agent connects to multiple MCP servers. Useful when tools are owned by different teams or have different security boundaries.

### Tool-to-tool
An MCP tool can call another tool (or another server). Keep this explicit and logged.

---

## 2. Coding Standards for MCP Tools

```python
from fastmcp import FastMCP
from pydantic import BaseModel, Field

mcp = FastMCP("OrderTools")

class RefundRequest(BaseModel):
    order_id: str = Field(..., description="The order ID")
    reason: str = Field(..., min_length=5, description="Reason for refund")
    amount: float = Field(..., gt=0, description="Refund amount")

@mcp.tool
def create_refund(request: RefundRequest) -> str:
    """Create a refund request. Does not execute the refund; returns a request ID for approval."""
    # Validate business rules in code, not only in the prompt
    if request.amount > 500:
        return "Error: Amount exceeds auto-approval limit. Escalate."
    
    # In production: write to DB, return ID
    return f"Refund request created for order {request.order_id}"
```

**Rules:**
- Use Pydantic models for tool inputs when arguments are non-trivial.
- Docstrings must clearly describe what the tool does and what it does *not* do.
- Prefer returning structured data or clear status messages over free text.
- Validate business rules inside the tool, not only in the agent prompt.
- Never put secrets in tool code or responses.

---

## 3. Structured Returns (Recommended)

Prefer returning a dict or Pydantic model so the agent can reason about status:

```python
from typing import Literal

class ToolResult(BaseModel):
    status: Literal["success", "error", "needs_approval"]
    message: str
    data: dict | None = None

@mcp.tool
def create_refund(request: RefundRequest) -> ToolResult:
    """Create a refund request. Returns needs_approval if amount is high."""
    if request.amount > 500:
        return ToolResult(
            status="needs_approval",
            message="Amount exceeds limit",
            data={"order_id": request.order_id, "amount": request.amount}
        )
    return ToolResult(
        status="success",
        message="Refund request created",
        data={"request_id": "ref_123"}
    )
```

This makes it easier for the agent (or a human-in-the-loop node) to decide the next step.

---

## 4. Transports

| Transport | Use case | Notes |
|-----------|----------|-------|
| `stdio` | Local agents, CLI tools, development | Simple, process-based |
| Streamable HTTP / SSE | Remote servers, multiple clients | Requires auth, proper error handling, and connection management |

For production remote servers, prefer Streamable HTTP with authentication.

---

## 5. Security Practices

- **Least privilege:** Each tool should do the minimum necessary.
- **Authentication:** Remote MCP servers must require auth (API key, OAuth, etc.).
- **Input validation:** Use Pydantic. Reject unexpected fields.
- **No side effects without approval:** Tools that modify data should return a request ID or require an explicit confirmation step.
- **Logging:** Log tool name, arguments (redacted), and result status. Never log secrets or full PII.
- **Rate limiting:** Protect expensive or sensitive tools.
- **Idempotency:** For tools that create or modify resources, accept an idempotency key when possible.

---

## 6. Error Handling

```python
@mcp.tool
def get_order(order_id: str) -> str:
    """Get order details. Returns error message if not found."""
    try:
        order = db.get_order(order_id)
        if not order:
            return f"Error: Order {order_id} not found"
        return f"Order {order_id}: {order.status}"
    except Exception as e:
        # Log the real error server-side
        logger.error(f"Failed to get order {order_id}: {e}")
        return "Error: Unable to retrieve order. Please try again."
```

Return clear, non-sensitive error messages to the agent. Log detailed errors server-side.

---

## 7. Client Patterns

### LangChain MCP Adapter (conceptual)

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "orders": {
        "command": "python",
        "args": ["order_server.py"],
        "transport": "stdio",
    },
    "policies": {
        "url": "http://localhost:8000/mcp",
        "transport": "streamable_http",
    }
})

tools = await client.get_tools()
# Pass tools to your LangGraph agent
```

**Must know:** The client discovers tools via `list_tools`, then calls them via `call_tool`. The agent sees a unified tool list.

---

## 8. Approval Pattern for Side Effects

When a tool needs human approval:

1. Tool returns `status="needs_approval"` and a request ID.
2. Agent (or LangGraph node) pauses with `interrupt()`.
3. Human approves or rejects.
4. A second tool (`confirm_refund(request_id)`) executes the action only after approval.

This keeps the MCP tool itself simple and moves the approval decision into the agent graph.

---

## 9. Production Checklist

- [ ] Tools have clear docstrings and typed inputs
- [ ] Business rules enforced in code
- [ ] Authentication on remote servers
- [ ] Input validation with Pydantic
- [ ] Structured or clear error returns
- [ ] Logging without secrets/PII
- [ ] Least-privilege tool design
- [ ] Side-effect tools require approval or return request IDs
- [ ] Timeouts and rate limits where appropriate
- [ ] Health check or simple connectivity test
- [ ] Idempotency for create/update tools where practical

---

## 10. Interview Points

- “Why MCP instead of hard-coded tools?” → Reusability, separation of concerns, standardized discovery.
- “How do you secure an MCP server?” → Auth, validation, least privilege, no secrets in responses, logging.
- “stdio vs HTTP?” → stdio for local/dev; HTTP/SSE for remote multi-client production.
- “How does the client discover tools?” → `list_tools` then `call_tool`.
- “How do you handle a tool that needs approval?” → Return a request ID or `needs_approval` status; pause the graph with `interrupt()`; execute only after confirmation.

---

*Complements [MCP-SERVER-CLIENT-AND-SUPPORT-APP.md](MCP-SERVER-CLIENT-AND-SUPPORT-APP.md) and [MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md](MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md).*
