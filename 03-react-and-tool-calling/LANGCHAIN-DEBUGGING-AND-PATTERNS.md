# LangChain — Debugging Scenarios & Pattern Cheat Sheet

> Practical debugging and quick patterns for RAG and agents.

---

## Common Failures & Fixes

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Irrelevant chunks | Chunking too large/small, or pure dense search | Tune chunk size; add hybrid + rerank |
| Hallucinated facts | Weak grounding | Require citations; check Faithfulness; tighten prompt |
| Missing part of answer | Low recall | Multi-query or decomposition; increase k then rerank |
| Slow responses | Large context or no streaming | Stream tokens; cache embeddings; smaller routing model |
| Agent loops | No max iterations / vague tools | Set recursion/max turns; clearer tool descriptions |
| No source attribution | Metadata dropped | Keep source/page on every chunk and cite them |
| Eval scores unexplained | No golden set | Build 20–50 labeled examples; track Context Precision + Faithfulness |

---

## Pattern Cheat Sheet

### Basic RAG chain
Load → Split → Embed → Store → Retrieve → Prompt → LLM

### Production retrieval
Hybrid (dense + BM25) → RRF → Rerank → Generate with citations

### Agent with tools
`create_agent` + least-privilege tools + max iterations + optional HITL on write actions

### Evaluation
Golden set → RAGAS (or custom Hit@K + faithfulness) → iterate

---

## Spot-the-Bug (LangChain)

**S93.** Chunks have no source metadata.  
*Bug:* Cannot cite or filter. Always attach source/page when splitting.

**S94.** Agent given every tool including delete/send.  
*Bug:* Excess privilege. Give only the tools required for the task.

**S95.** RAG “works” in demo but no eval numbers.  
*Bug:* No measurement. Add a small golden set and at least one metric.

**S96.** Pure vector search on error codes / SKUs.  
*Bug:* Dense search misses exact tokens. Add BM25/hybrid.

**S97.** No streaming and no timeout on tools.  
*Bug:* Poor UX and hung requests. Stream responses and set tool timeouts.

---

## Diagram — Debug Flow

```mermaid
flowchart TD
    Bad[Bad answer] --> Q1{Right docs retrieved?}
    Q1 -->|No| FixRet[Fix chunking / hybrid / query transform]
    Q1 -->|Yes| Q2{Answer grounded?}
    Q2 -->|No| FixGen[Tighten prompt / add faithfulness check]
    Q2 -->|Yes| Q3{Complete?}
    Q3 -->|No| FixRecall[Increase recall / decompose]
    Q3 -->|Yes| OK[Ship]
```

---

## Related
- [LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md](LANGCHAIN-RAG-AND-AGENTS-FROM-TUTORIALS.md)
- [LANGCHAIN-INDUSTRY-PRACTICES-AND-PROJECTS.md](LANGCHAIN-INDUSTRY-PRACTICES-AND-PROJECTS.md)
- [DEBUGGING-SCENARIOS.md](../08-projects-and-interview/DEBUGGING-SCENARIOS.md)
