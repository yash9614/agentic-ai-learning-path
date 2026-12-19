# Sourangshupal LangGraph Tutorials — Best of (LangGraph 1.1.x)

> Extracted from the progressive 13-notebook series + `app/` examples.  
> Focus: concepts, diagrams, industry practices, and interview relevance.

**Source:** sourangshupal/langraph-tutorials (LangGraph 1.1.9 series)

---

## Series Map

```mermaid
flowchart LR
    N01[01 Intro] --> N02[02 Routing]
    N02 --> N03[03 Tools]
    N03 --> N04[04 Memory]
    N04 --> N05[05 HITL + Streaming]
    N05 --> N06[06 Parallel + Subgraphs]
    N06 --> N07[07 Production]
    N07 --> N08[08 Command + LTM]
    N08 --> N09[09 Multi-Agent]
    N09 --> N10[10 Testing + Platform]
    N10 --> N11[11 Langfuse]
    N11 --> N12[12 MCP]
    N12 --> N13[13 A2A]
```

| Notebook | Core idea | Industry practice |
|----------|-----------|-------------------|
| 01 | StateGraph, nodes, edges, MessagesState | Start simple; use built-in message state |
| 02 | Conditional edges | Route by intent/category before heavy work |
| 03 | Tools + function calling | Least-privilege tools; clear tool descriptions |
| 04 | Checkpointer + thread_id | Durable memory; never rely on in-memory for prod |
| 05 | interrupt() + Command(resume), streaming modes | HITL for high-risk; stream tokens for UX |
| 06 | Parallel + subgraphs | Fan-out independent work; isolate specialists |
| 07 | Caching, guardrail hooks, LangSmith, lifecycle callbacks | Observability and cost control from day one |
| 08 | Command, functional API, long-term store | Separate short-term thread vs long-term user facts |
| 09 | Supervisor, Swarm, custom coordinator | Choose architecture by coupling needs |
| 10–11 | Testing + LangSmith / Langfuse | Trace every production run |
| 12–13 | MCP and A2A | Standardize tool and agent interoperability |

---

## Key Diagrams

### HITL Resume

```mermaid
flowchart TD
    A[Invoke] --> B{interrupt?}
    B -->|Yes| C[Pause + save checkpoint]
    C --> D[Human decision]
    D --> E[Command resume]
    E --> F[Continue graph]
    B -->|No| F
```

### Multi-Agent Choices

```mermaid
flowchart TD
    Need{Coupling?}
    Need -->|Tight control| Sup[Supervisor]
    Need -->|Peer handoff| Swarm[Swarm]
    Need -->|Custom| Coord[Custom coordinator]
```

### Production Observability

```mermaid
flowchart LR
    App[LangGraph App] --> LS[LangSmith traces]
    App --> LF[Langfuse optional]
    LS --> Eval[Offline evals]
    LF --> Cost[Cost / latency dashboards]
```

---

## Industry Practices Highlighted

1. **Durable checkpoints** — SQLite/Postgres, not InMemory, for anything that must survive restart.
2. **Streaming** — `messages` for chat UIs; combine with `updates` for progress.
3. **Guardrails** — pre/post model hooks or middleware before tools run.
4. **Observability** — LangSmith (zero-code) or Langfuse; log tool calls and token use.
5. **Least privilege** — specialists get only the tools they need.
6. **Recursion limits + business counters** — prevent infinite tool loops.
7. **Separate memory layers** — thread checkpointer (conversation) vs store (user facts).
8. **Node caching** — cache expensive pure nodes where inputs are stable.
9. **Inter-agent error handling** — don’t let one specialist failure crash the whole system.
10. **MCP / A2A** — use standards when tools or agents must be shared across apps.

---

## App Folder Highlights (`app/`)

| File | Pattern |
|------|---------|
| 01–05 Send variants | Basic, specialist, variable, chained, Send+Command |
| 06 subgraphs | Subgraph composition |
| 07 multiagent | Multi-agent wiring |
| 08 map_reduce | Classic map-reduce |
| 09 deferred_nodes | Deferred execution |
| 10 command_parent | Return control to parent |

---

## Interview Tie-ins

- Explain StateGraph vs a chain
- When to use conditional edges vs Command
- How interrupt + checkpointer enables HITL that survives restart
- Supervisor vs Swarm trade-offs
- Why stream `messages` for a UI
- How you would add LangSmith to a production agent

---

## Related in This Repo
- [LANGGRAPH-FOUNDATIONS-TO-HITL.md](../02-langgraph-basics/LANGGRAPH-FOUNDATIONS-TO-HITL.md)
- [LANGGRAPH-CORE-PATTERNS-WORKED.md](../02-langgraph-basics/LANGGRAPH-CORE-PATTERNS-WORKED.md)
- [LANGGRAPH-ADVANCED-PATTERNS-EXPANDED.md](../02-langgraph-basics/LANGGRAPH-ADVANCED-PATTERNS-EXPANDED.md)

**Status:** Best-of extract from the full sourangshupal LangGraph 1.1.x tutorial series.
