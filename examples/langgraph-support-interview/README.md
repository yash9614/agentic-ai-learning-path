# LangGraph Support Interview Demo

Runnable code for the [Codebasics LangGraph interview questions](../../08-projects-and-interview/CODEBASICS-LANGGRAPH-INTERVIEW.md).

```bash
uv sync
uv run --locked python support_demo.py
```

The default run is offline and uses synthetic orders. It checks:

- A `create_agent` pricing tool computes an order total with `Decimal` and exposes only the order ID to the model.
- One customer cannot read another customer's order or conversation.
- A LangGraph support workflow routes FAQs and order questions, pauses for human review, and resumes the correct thread.

For an optional live run of the pricing agent, set `GROQ_API_KEY` and run `uv run --locked python support_demo.py --live`. It uses `openai/gpt-oss-20b` by default; set `GROQ_MODEL` to choose another Groq model.

The demo uses `InMemorySaver` and an in-memory ownership map. Production should store checkpoints with `PostgresSaver` and keep the ownership map in the application database.

Invalid classifier confidence (NaN, infinity, or a value outside 0 to 1) is routed to human review instead of being treated as a confident answer.

An empty or whitespace-only reviewer reply is rejected with `ValueError` before the graph resumes. The interrupt stays pending, so the case remains escalated until a non-empty reply arrives.

The FAQ lookup returns LangChain `Document` objects and is traced as a retriever, so LangSmith can show the retrieved documents.

Run the edge-case tests with `uv run --locked python -m unittest test_support_demo.py`.
