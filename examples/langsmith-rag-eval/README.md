# LangSmith RAG Tracing and Evaluation Demo

The course session on LangSmith published no code, so this is a small RAG demo written for this repo. It is the canonical example for the [LLM Observability guide](../../06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md).

- `@traceable` on the retriever (`run_type="retriever"`), the generator (`run_type="llm"`) and the pipeline, so each step is its own run in the trace tree.
- A **synthetic** dataset (`synthetic_dataset.json`): six knowledge-base snippets and seven questions, including one the knowledge base cannot answer. No real customer data.
- Online: uploads the dataset once and runs `client.evaluate(...)` with three custom evaluators (`retrieval_hit`, `answer_contains_reference`, `grounded`) to create an experiment.
- Offline: runs the same pipeline and evaluators locally and prints mean scores plus **P50 / P99** latency (nearest-rank).

**When is tracing automatic?** LangChain and LangGraph runs are traced when `LANGSMITH_TRACING=true`. Plain OpenAI SDK or CrewAI code is not: add `@traceable` to your functions or wrap the client with `langsmith.wrappers.wrap_openai(OpenAI())`.

## Run

```bash
uv sync
uv run rag_eval.py offline      # no keys needed

# online
export LANGSMITH_API_KEY=...    # plus LANGSMITH_TRACING=true, LANGSMITH_PROJECT=synthetic-support-rag
export GROQ_API_KEY=...         # optional: open-weight model on Groq instead of the extractive generator
uv run rag_eval.py online

uv run test_offline.py
```

Verified offline (extractive generator): retrieval_hit 1.0, answer_contains_reference 1.0, grounded 1.0; `test_offline.py` 7/7 checks passed. The online path was import- and syntax-checked only (no LangSmith key on the build machine).
