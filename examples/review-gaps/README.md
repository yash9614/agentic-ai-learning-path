# Review-Gap Examples

Runnable examples for the guides added after the external review. Keys come from environment variables only; nothing is committed.

| File | What it shows | Needs | Runs offline? | Guide |
|------|---------------|-------|---------------|-------|
| [`langgraph_mechanics.py`](langgraph_mechanics.py) | Parallel + reducer, `Send` map-reduce, subgraph as node, `Command(goto=...)`, `interrupt()`/resume with SQLite across a restart, sync + async streaming | `langgraph`, `langgraph-checkpoint-sqlite` | Yes | [LangGraph Mechanics](../../02-langgraph-basics/LANGGRAPH-MECHANICS-SEND-SUBGRAPHS-CHECKPOINTS-STREAMING.md) |
| [`langgraph_postgres_checkpointer.py`](langgraph_postgres_checkpointer.py) | `PostgresSaver`, `setup()`, pause and resume a thread from a new connection | `langgraph-checkpoint-postgres`, Postgres | Needs Postgres | same |
| [`pgvector_store.py`](pgvector_store.py) | `langchain-postgres` `PGVector`, local `BAAI/bge-small-en-v1.5` embeddings, metadata filter, MMR retriever | `langchain-postgres`, `langchain-huggingface`, pgvector Postgres | Needs Postgres | [Secure Enterprise RAG §9](../../04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md#9-pgvector-with-langchain-langchain-postgres-pgvector) |
| [`crewai_crew_and_flow.py`](crewai_crew_and_flow.py) | CrewAI agents, tasks, sequential crew, custom tool, Groq LLM, Flow with router | `crewai`; `GROQ_API_KEY` for `kickoff` | Flow yes; crew needs key | [CrewAI §9](../../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md#9-groq--open-weight-llm-configuration-and-a-runnable-example) |
| [`openai_agents_sdk_groq.py`](openai_agents_sdk_groq.py) | Agents SDK agent, function tool, handoff, input guardrail, `SQLiteSession`, Groq via `OpenAIChatCompletionsModel` | `openai-agents`; `GROQ_API_KEY` to run | Build yes; run needs key | [OpenAI Agents SDK](../../06-workflows-and-routing/OPENAI-AGENTS-SDK.md) |
| [`ragas_eval_groq.py`](ragas_eval_groq.py) | RAGAS faithfulness, answer relevancy, context precision, context recall with a Groq judge | `ragas`, `openai`; `GROQ_API_KEY` to score | Dataset print only | [RAGAS Evaluation](../../04-agentic-rag/RAGAS-EVALUATION-RUNNABLE.md) |

## Run

```bash
pip install langgraph langgraph-checkpoint-sqlite langgraph-checkpoint-postgres "psycopg[binary]" \
            langchain-postgres langchain-huggingface sentence-transformers crewai openai-agents ragas openai

python langgraph_mechanics.py

docker run -d --name pgvector -e POSTGRES_PASSWORD=postgres -p 5432:5432 pgvector/pgvector:pg17
export DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:5432/postgres
python langgraph_postgres_checkpointer.py
DATABASE_URL=postgresql+psycopg://postgres:postgres@127.0.0.1:5432/postgres python pgvector_store.py

python crewai_crew_and_flow.py
python openai_agents_sdk_groq.py
python ragas_eval_groq.py
```

Check imports without API keys: `python3 scripts/smoke_test_example_imports.py`.
