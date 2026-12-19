# LangGraph Production Practices (from sourangshupal Notebook 07+)

> Pending high-value items from the tutorials: caching, guardrails, observability, retries, time travel, deployment checklist.

---

## 1. Node-Level Caching

Cache pure, expensive nodes when inputs are stable.

```python
# Conceptual (LangGraph 1.1.x style)
# Use cache policy on nodes that do heavy retrieval or computation
# Invalidate when underlying data changes
```

**Practice:** Cache retrieval or enrichment steps; do not cache nodes that must see fresh user input or side effects.

## 2. Pre/Post Model Hooks & Middleware

- **Pre-model:** validate input, inject system rules, strip secrets
- **Post-model:** check output schema, block unsafe tool calls, redact PII
- Official middleware in LangGraph 1.1.x can wrap these concerns

**Practice:** Put least-privilege and safety checks in middleware, not only in prompts.

## 3. Observability

- **LangSmith:** zero-code tracing of runs, tools, tokens
- **Langfuse:** alternative for cost/latency dashboards
- Log: thread_id, user_id, tool name, latency, token counts

```mermaid
flowchart LR
    Graph[LangGraph] --> Trace[LangSmith / Langfuse]
    Trace --> Debug[Debug failed runs]
    Trace --> Cost[Cost & latency]
```

## 4. Retry Policies & Error Handling

- Retry transient tool/API failures with backoff
- Distinguish retryable vs permanent errors
- In multi-agent setups, contain specialist failures so one bad node doesn’t kill the graph
- Always have a recursion limit + business retry counter

## 5. Time Travel & State Inspection

- Checkpointers store state after each step
- You can inspect or fork from an earlier checkpoint (time travel)
- Useful for debugging and for “undo” style HITL

## 6. Production Deployment Checklist

- [ ] Durable checkpointer (Postgres/SQLite), not InMemory
- [ ] Secrets in env / secret manager
- [ ] Streaming enabled for user-facing paths
- [ ] Observability (LangSmith or equivalent) on
- [ ] Recursion limit + max tool rounds set
- [ ] Least-privilege tools per agent/node
- [ ] Eval set + at least one metric reported
- [ ] HITL path tested for restart survival (if used)
- [ ] Timeouts on external tools
- [ ] Logging without leaking PII or API keys

## 7. Capstone Pattern (from notebook)

Enterprise customer support style system:
- Classify → route to specialist or RAG
- Optional HITL on low confidence
- Persist thread
- Trace everything

Maps directly to this repo’s Project 1 + Project 2.

---

## Related
- [SOURANGSHUPAL-LANGGRAPH-TUTORIALS-BEST-OF.md](SOURANGSHUPAL-LANGGRAPH-TUTORIALS-BEST-OF.md)
- [LANGGRAPH-ADVANCED-PATTERNS-EXPANDED.md](../02-langgraph-basics/LANGGRAPH-ADVANCED-PATTERNS-EXPANDED.md)
