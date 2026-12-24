# Production Patterns: Runnable Examples

Copy-pasteable examples that accompany the industry guides on MCP, A2A security, production approvals and observability. No keys are committed; everything reads credentials from environment variables.

| File | What it shows | Needs | Guide |
|------|---------------|-------|-------|
| [`mcp_notes_server.py`](mcp_notes_server.py) | MCP server with tools, prompts, resources, a resource template and idempotent subscriptions | `mcp` | [MCP Resources, Subscriptions & A2A Security](../../07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md#9-code-lab-runnable-examples) |
| [`mcp_notes_client.py`](mcp_notes_client.py) | MCP client that lists, reads, subscribes and receives update notifications (no LLM) | `mcp` | same |
| [`a2a_hotel_agent_server.py`](a2a_hotel_agent_server.py) | A2A Agent Card, `AgentExecutor`, Starlette API-key middleware with hashed keys, per-skill scopes, `REJECTED` | `a2a-sdk[http-server]`, `uvicorn` | same |
| [`a2a_hotel_agent_client.py`](a2a_hotel_agent_client.py) | Reads the public card, discovers the key header, runs the five auth outcomes | `a2a-sdk`, `httpx` | same |
| [`refund_approval_service.py`](refund_approval_service.py) | Deterministic refund rules, ownership check, idempotency key, locked approval with re-validation and audit log (SQLite, offline) | stdlib | [Production Approvals](../../06-workflows-and-routing/PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md#10-code-lab-deterministic-rules-idempotent-requests-and-locked-approvals) |
| [`langgraph_hitl_approval.py`](langgraph_hitl_approval.py) | LangGraph `interrupt()` / `Command(resume=...)` approval (offline) | `langgraph` | same |
| [`langsmith_rag_tracing_eval.py`](langsmith_rag_tracing_eval.py) | `@traceable` retriever, RAG chain on Groq, custom evaluators and `evaluate()` | `langsmith`, `langchain`, `langchain-groq`, `GROQ_API_KEY` | [LLM Observability](../../06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md#11-code-lab-tracing-and-evaluating-a-rag-pipeline) |
| [`litellm_fallback_chain.py`](litellm_fallback_chain.py) | LiteLLM Router fallback chain across open-weight providers | `litellm`, `GROQ_API_KEY` | same |

## Run

```bash
pip install "mcp>=1.30" "a2a-sdk[http-server]>=1.4" uvicorn langgraph langsmith langchain langchain-groq litellm httpx

python mcp_notes_server.py            # terminal 1
python mcp_notes_client.py            # terminal 2

export HOTEL_READER_KEY=... HOTEL_BOOKER_KEY=...   # any random strings, demo only
python a2a_hotel_agent_server.py      # terminal 1
python a2a_hotel_agent_client.py      # terminal 2

python refund_approval_service.py
python langgraph_hitl_approval.py
python langsmith_rag_tracing_eval.py  # needs GROQ_API_KEY; evaluation upload also needs LANGSMITH_API_KEY
python litellm_fallback_chain.py      # needs GROQ_API_KEY
```

The MCP examples use the official SDK's built-in FastMCP (`from mcp.server.fastmcp import FastMCP`, `transport="streamable-http"`). The course used the standalone `fastmcp` package (`from fastmcp import FastMCP`, `transport="http"`); the decorators are the same.
