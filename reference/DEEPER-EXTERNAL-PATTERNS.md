# Deeper Patterns from External Repos

> Additional high-value material beyond the best-of list.  
> Still supports the Telusko spine and the two priority projects.

---

## d-hackmt/langgraph-life — Components & Workflows

### 02-langgraph-components
| Notebook | Pattern | Use |
|----------|---------|-----|
| 1-streaming.ipynb | Streaming modes | `/triage/stream` in Project 1 |
| 3-DataclassStateSchema / 4-pydantic | State schema choices | Prefer Pydantic for validation |
| 6-chatbotswithmultipletools | Multi-tool agent | Triage agent that can search + classify |
| 7-ReActAgents | Classic ReAct loop | Core agent pattern |

### 04-workflows (five patterns)
Already mapped elsewhere; notebooks are the cleanest reference implementations:
- Prompt chaining
- Parallelization
- Routing
- Orchestrator-worker
- Evaluator-optimizer

**Project 1 application:** Routing (ticket category) + optional evaluator-optimizer (score the suggested resolution).

---

## sourangshupal/genai-langchain-tutorials — Retrieval Quality

| Notebook | Technique | When to use in Project 1 |
|----------|-----------|---------------------------|
| 02_fusion_retrieval | Hybrid / fusion | Better recall on support tickets |
| 03_reranking | Rerank top-k | Improve precision before generation |
| 04_query_transformations | HyDE, multi-query, decomposition | Complex or vague tickets |
| RAGAS notebooks | Evaluation metrics | Report real numbers in the eval script |

---

## sunnysavita10/langgraph-end-to-end — Multi-agent shapes

| File | Pattern |
|------|---------|
| supervisor_agent.ipynb | Classic supervisor |
| network_multiagent_system.ipynb | Peer / network style |
| research_analyst_multiagent.ipynb | Research + analyst roles |
| multiagentsystem-handwrittennotes.pdf | Design notes |

Useful later if the triage agent grows into a multi-specialist system. Not required for Project 1 v1.

---

## Practical Additions for the Two Projects

| Need | Best external source | Local place |
|------|----------------------|-------------|
| Streaming responses | d-hackmt 1-streaming + sourangshupal 05 | Project 1 `/triage/stream` |
| Better retrieval | sourangshupal fusion + rerank | Project 1 ingest + retrieve |
| Eval numbers | sourangshupal RAGAS | Project 1 eval script |
| HITL resume | sourangshupal 05 + d-hackmt 05-HITL | Project 2 |
| Category routing | d-hackmt 3-Routing | Project 1 classifier node |
| Optional multi-agent | sunnysavita10 supervisor | Future extension |

---

## Suggested Next Exploration Order

1. d-hackmt `1-streaming.ipynb` and `3-Routing.ipynb`
2. sourangshupal `02_fusion_retrieval` and `03_reranking`
3. d-hackmt `2-CorrectiveRAG.ipynb`
4. sourangshupal RAGAS notebook (for the eval script)
5. (Later) sunnysavita10 `supervisor_agent.ipynb`

---

## Links
- https://github.com/d-hackmt/langgraph-life/tree/main/02-langgraph-components
- https://github.com/d-hackmt/langgraph-life/tree/main/04-workflows
- https://github.com/sourangshupal/genai-langchain-tutorials
- https://github.com/sunnysavita10/langgraph-end-to-end/tree/main/multiagent_system

**Status:** Deeper supporting patterns. Priority remains shipping Project 1.
