# CrewAI Support-Triage Demo (and the same router in LangGraph)

One clean CrewAI demo for the [CrewAI guide](../../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md): a support ticket is classified, a reply is drafted, refunds go to a human reviewer, and every step is persisted.

| File | What it shows |
| --- | --- |
| `triage_crew/crew.py` + `triage_crew/config/*.yaml` | `@CrewBase`, `agents.yaml` / `tasks.yaml` (the layout `crewai create crew` generates), task `context`, `output_pydantic`, a guardrail with `guardrail_max_retries=2`, task callbacks, run limits `max_iter`, `max_rpm`, `max_execution_time` |
| `support_flow.py` | Flow with Pydantic state, `@start`, `@listen`, `@router`, `@persist`, a `@human_feedback` branch (`approved` / `rejected`), resume vs fork, and `usage_metrics` |
| `conversational_support.py` | Conversational flow (`@ConversationConfig`) where `handle_turn()` answers the next chat message in the same session |
| `knowledge_demo.py` | txt / csv / json knowledge sources with a local sentence-transformer embedder |
| `langgraph_version.py` | The same router in LangGraph: `StateGraph`, conditional edges, `interrupt()` for review, SQLite checkpointer |
| `fake_llm.py` | A `crewai` `BaseLLM` subclass with fixed answers, so everything runs without keys |

## Run

```bash
uv sync --locked
uv run support_flow.py            # offline fake model unless GROQ_API_KEY is set
uv run conversational_support.py
uv run knowledge_demo.py
uv run langgraph_version.py
uv run --locked test_offline.py   # no keys needed
```

With a key, the crew and the conversational flow use Groq:

```bash
export GROQ_API_KEY=...                       # open-weight model on Groq
export CREWAI_MODEL=groq/llama-3.3-70b-versatile   # optional
export CREWAI_INTERACTIVE_REVIEW=1            # optional: ask for the review answer on the console
uv run support_flow.py
```

`@human_feedback` asks on the console by default. Offline runs use a scripted reviewer provider instead, so no terminal input is needed.
