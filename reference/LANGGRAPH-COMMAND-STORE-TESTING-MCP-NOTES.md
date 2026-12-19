# Command, Store, Testing & MCP Notes (sourangshupal 08, 10, 12)

> Final high-value extract from the tutorials zip.  
> After this, prioritize building Project 1 over more notebook summaries.

---

## 1. Command for HITL Resumption (Notebook 08)

```python
from langgraph.types import Command

# After interrupt, resume with
graph.invoke(Command(resume="approved"), config)
```

Command can also carry `update` and `goto` for dynamic control.

## 2. Functional API ↔ StateGraph

LangGraph supports both:
- **StateGraph** — explicit nodes/edges (best for complex control)
- **Functional API** — more linear/async style

They can interoperate. Prefer StateGraph when you need reducers, parallel, or HITL clarity.

## 3. Store Namespaces (Long-Term Memory)

```python
# Conceptual
# store.put(namespace, key, value)
# store.get(namespace, key)
# Namespace often includes user_id so facts stay isolated
```

**Practice:**  
- Checkpointer + `thread_id` → conversation  
- Store + `user_id` namespace → durable user facts  

Never mix users in the same namespace.

## 4. Testing & Observability (Notebook 10)

- Unit-test individual nodes with fake state
- Integration-test the compiled graph with a fixed thread_id
- Use LangGraph Platform / LangSmith for trace inspection
- Assert on final state and on key intermediate fields

## 5. MCP Ticket Server Pattern (Notebook 12)

- MCP uses JSON-RPC style tool calls
- Example: custom ticket server exposing tools an agent can call
- Inspector CLI helps test tools without a full agent
- Fits Project 1 if you later expose triage tools via MCP

```mermaid
flowchart LR
    Agent[LangGraph Agent] --> MCP[MCP Client]
    MCP --> Server[Ticket MCP Server]
    Server --> Tools[search / update ticket tools]
```

---

## When to stop extracting

You now have:
- Series overview + diagrams + industry practices
- Production checklist
- Interview questions Q139–Q148
- Debugging scenarios S88–S92
- This Command/store/testing/MCP note

**Next highest leverage:** implement Project 1 (support-ticket triage) using these patterns.

## Related
- [SOURANGSHUPAL-LANGGRAPH-TUTORIALS-BEST-OF.md](SOURANGSHUPAL-LANGGRAPH-TUTORIALS-BEST-OF.md)
- [LANGGRAPH-PRODUCTION-PRACTICES-FROM-TUTORIALS.md](LANGGRAPH-PRODUCTION-PRACTICES-FROM-TUTORIALS.md)
