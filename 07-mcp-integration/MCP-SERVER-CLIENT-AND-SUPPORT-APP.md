# MCP Server, Client & Support App Architecture

> Synthesized from Telusko's `MCP (Part - 2) 13-09-2026`, `MCP (Part -3) 19-09-2026`, `MCP (Part - 4) 20-09-2026`, and `Building a Support App with MCP 11-10-2026`.

---

## 1. Progressive MCP Patterns (Parts 2–4)

The Telusko MCP sequence builds from a minimal tool call up to authenticated production servers:

| Stage | Telusko Lesson | Core Pattern |
|-------|----------------|--------------|
| **1. First MCP Call** | `01_first_mcp_call` | Minimal `FastMCP` server exposing `@mcp.tool()` over `stdio` transport + Python client calling `session.call_tool()` |
| **2. Sessions** | `02_session_mcp` | Persistent `ClientSession` lifecycle (`initialize()`, `list_tools()`, `list_resources()`, `list_prompts()`) |
| **3. Streamable HTTP** | `03_call_mcp_http` | Switching transport from local `stdio` to network-accessible **Streamable HTTP** so multiple backends/agents can share one MCP server |
| **4. Notifications** | `04-notification` | Server-to-client progress & log notifications during long-running tool calls |
| **5. Tool-to-Tool Composition** | `05_tool_to_tool` | Chaining or delegating across `stdio` and `http` MCP servers |
| **6. Structured Error Handling** | `06_error_handling` | Returning actionable, non-crashing tool errors (`isError=True`) so the LLM can recover instead of crashing the agent loop |
| **7. Authentication** | `07_authentication` | Bearer token / header verification on Streamable HTTP MCP endpoints so unauthenticated callers cannot invoke tools |
| **8. External MCP (GitHub)** | `08_github_mcp` | Connecting an agent client to an external third-party MCP server (GitHub MCP) with scoped tokens from `.env` |

### Transport Choice: `stdio` vs Streamable HTTP

- Use **`stdio`** for local single-user tools (IDE extensions, local CLI scripts, desktop apps) where the client spawns the server as a child process.
- Use **Streamable HTTP** for shared backend services, Docker containers, multi-user web apps, and remote microservices where authentication and horizontal scaling are required.

---

## 2. Support App with MCP Architecture (`Building a Support App with MCP 11-10-2026`)

The Telusko MCP capstone connects a web frontend, FastAPI backend, PostgreSQL database, and a dedicated FastMCP server with **role-based tool permissions**:

```mermaid
flowchart LR
    UI["Web Frontend<br/>(frontend/index.html)"] --> API["FastAPI Backend<br/>(backend/app.py)"]
    API --> AUTH["Auth & Permissions<br/>(common/auth.py + permissions.py)"]
    API --> LLM["Agent LLM<br/>(Groq Llama 3.3 / OpenAI)"]
    LLM <--> MCP["FastMCP Server<br/>(mcp_server/server.py)<br/>Streamable HTTP"]
    MCP --> PERM["Server-Side Permission Check<br/>(Role -> Allowed Tools)"]
    MCP --> DB[("PostgreSQL<br/>(database/schema.sql + seed.sql)")]
```

### Role-Based Tool Permissions (`common/permissions.py`)

Just like Enterprise RAG RBAC, **never rely on the prompt to restrict tool access**. Define an explicit role-to-tool allowlist enforced in Python on the server:

| Role | Allowed MCP Capabilities | Blocked Capabilities |
|------|-------------------------|----------------------|
| **`customer`** | Read own orders, check own tickets, search public FAQ | Refund approvals, reading other users' tickets, internal admin tools |
| **`support_agent`** | Read/update customer tickets, lookup orders, draft responses | Bulk deletions, role changes, high-value refunds above threshold |
| **`admin`** | Full ticket/order management, escalations, audit inspection | Still logged & validated by Pydantic input schemas |

### Connecting LangChain + Groq to an MCP Server

```python
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient

# Free-tier open-weight model driving MCP tools
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

client = MultiServerMCPClient({
    "support": {
        "transport": "streamable_http",
        "url": "http://localhost:8001/mcp",
        "headers": {"Authorization": "Bearer <scoped-token-from-env>"},
    }
})
# tools = await client.get_tools()
# Bind tools to your LangGraph agent / create_agent(llm, tools)
```

---

## 3. Production MCP Checklist

- **Validate every tool argument** with Pydantic / type hints and tight constraints.
- **Keep tool descriptions crisp**: state *when* to use the tool, *when not* to use it, and what error shape it returns.
- **Enforce auth + RBAC on the MCP server itself**, not only in the UI or system prompt.
- **Set timeouts and max output sizes** on MCP tool responses so a huge DB query cannot blow up the LLM context window.
