# Remaining High-Value Concepts & Project Ideas

> Final consolidation from Telusko notes + external repos.  
> After this, the highest leverage is shipping Project 1.

---

## LangGraph — Remaining Practical Items

| Concept | Source | One-line use |
|---------|--------|--------------|
| Parallel interrupts resume-by-id | Telusko 22 | Two approvers in one step |
| Subgraph private memory | Telusko 30–34 | Specialist doesn’t see full parent history |
| Dynamic conditional edges + path_map | Telusko 42 | Configurable ticket routers |
| Streaming `messages` + `updates` | sourangshupal 05 / d-hackmt | Demo UI for Project 1 |
| GraphRecursionError handling | Telusko / sourangshupal | Safety on tool loops |
| Long-term store (user facts) | sourangshupal 08 | Optional memory beyond thread |

## CrewAI — Remaining Practical Items

| Concept | Source | One-line use |
|---------|--------|--------------|
| PDFSearchTool / knowledge folder | Telusko Class | Quick RAG without custom vector code |
| `@persist` on Flows | Telusko Flows | Survive restarts in a Flow |
| Guardrail functions | Telusko | Reject bad structured output |
| Hierarchical + allow_delegation | Telusko | Manager-style support crew |
| Document → web fallback | d-hackmt Agentic-Rag-Crew-Ai | Hybrid knowledge pattern |

## More Project Ideas (optional, after the two priorities)

1. **Streaming triage demo** — add a minimal UI on top of Project 1 `/triage/stream`
2. **Category-specific specialists** — turn Project 1 into a 2-node supervisor (billing vs technical)
3. **CrewAI mirror** — same triage flow as a CrewAI Flow for comparison
4. **Eval dashboard** — small script + markdown table of Hit@K / accuracy over time
5. **Pre-retrieval filter** — add visibility/team metadata filter (from Telusko enterprise RAG notes)

## Concepts Worth One Practical Rep Each

- Custom reducer (keep highest / cheapest)
- Durable SQLite resume after process kill
- One corrective RAG loop (grade → rewrite)
- One CrewAI Flow with `@router`
- One streaming endpoint

---

## Rating Guidance

Once Project 1 ships with Docker + eval numbers, overall repo score moves from ~7.5 toward 8.5+.  
More guides beyond this point have diminishing returns.

Related:  
[LANGGRAPH-CORE-PATTERNS-WORKED.md](../02-langgraph-basics/LANGGRAPH-CORE-PATTERNS-WORKED.md) ·  
[CREWAI-CORE-PATTERNS-WORKED.md](../06-workflows-and-routing/CREWAI-CORE-PATTERNS-WORKED.md) ·  
[PROJECTS.md](../PROJECTS.md)
