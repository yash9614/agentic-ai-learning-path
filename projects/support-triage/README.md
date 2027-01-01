# Support Triage Agent

Runnable implementation of the two priority projects: [Project 1 — full spec](../../08-projects-and-interview/PROJECT-1-SUPPORT-TRIAGE-SPEC.md), a LangGraph + RAG support-ticket triage agent, and [Project 2 — HITL requirements](../../PROJECTS.md#project-2--hitl-approval-variant), the same agent with durable human approval.

All bundled data belongs to **Lumen Cart, a fictional store**, and is entirely synthetic. Replies, refunds and other actions are simulated: nothing is sent to a customer and no payment is made. The API has no authentication, so the published Docker ports bind to localhost only.

## Quick start with Docker

From the repository root:

~~~bash
cd projects/support-triage
docker compose up --build -d --wait
curl http://localhost:8000/health
~~~

On Windows PowerShell, use `curl.exe` instead of `curl`. The first build downloads dependencies and the embedding model.

`docker compose up` starts PostgreSQL 19 with pgvector 1.0.0, runs a one-off `ingest` service, then starts the app. The one-off service finishing with exit code 0 is expected. Interactive API docs are at http://localhost:8000/docs.

Re-run ingestion at any time. It updates existing documents and removes documents that are no longer in the data files:

~~~bash
docker compose exec app python ingest.py
~~~

Stop the stack while keeping the database:

~~~bash
docker compose down
~~~

To configure anything, copy `.env.example` to `.env` (PowerShell: `Copy-Item .env.example .env`) before starting. `.env` is gitignored. Compose overrides `DATABASE_URL` inside the containers so they reach the `db` service.

## Try it

Project 1 — classify and suggest a resolution:

~~~bash
curl -s http://localhost:8000/triage -H 'Content-Type: application/json' -d '{"text":"My mobile app crashes every time I try to view my orders.","synthetic":true}'
~~~

Streaming (Server-Sent Events):

~~~bash
curl -N http://localhost:8000/triage/stream -H 'Content-Type: application/json' -d '{"text":"Where can I find an invoice for my purchase?","synthetic":true}'
~~~

Project 2 — the same endpoint with `"hitl": true`:

~~~bash
curl -s http://localhost:8000/triage -H 'Content-Type: application/json' -d '{"ticket_id":"refund-demo","text":"The warehouse received my returned headphones. When will I receive a refund?","hitl":true,"synthetic":true}'

curl -s http://localhost:8000/approvals
curl -s http://localhost:8000/tickets/refund-demo

# Optional: restart the app to check that the pending ticket survives
docker compose restart app

curl -s http://localhost:8000/resume -H 'Content-Type: application/json' -d '{"thread_id":"refund-demo","decision":"approve","reviewer":"demo-reviewer"}'
~~~

Set `decision` to `reject` to reject. When approving, you can also send `edited_response`. On Windows PowerShell, save the JSON body to a file and send it with `curl.exe --data-binary "@body.json"` to avoid quoting problems.

Reusing a `ticket_id` with the same request returns the saved run, or continues it if a failure interrupted it. Reusing the ID for a different request, or resuming a ticket that is not pending, returns HTTP 409.

### Captured request and response

Captured from the Dockerized app in **offline** mode on 2 January 2027 (IST). Full capture: [samples/triage.json](samples/triage.json).

Request:

~~~json
{
  "ticket_id": "demo-1",
  "text": "My mobile app crashes every time I try to view my orders.",
  "synthetic": true
}
~~~

Response:

~~~json
{
  "thread_id": "demo-1",
  "status": "completed",
  "hitl": false,
  "mode": "offline",
  "model": null,
  "category": "technical",
  "confidence": 0.95,
  "priority": "medium",
  "queue": "technical-support",
  "suggestion": "If the mobile app crashes or freezes, update the app from the app store, restart the phone and clear the app cache. If the problem continues, reinstall the app and send the device model and app version to technical support. The website remains available while troubleshooting the mobile app. [KB-TEC-APP]",
  "citations": [
    {
      "id": "KB-TEC-APP",
      "kind": "policy",
      "title": "Mobile app crashes or freezes",
      "category": "technical",
      "severity": "medium",
      "score": 0.7341
    },
    {
      "id": "PT-002",
      "kind": "ticket",
      "title": "Resolved synthetic ticket PT-002",
      "category": "technical",
      "severity": "medium",
      "score": 0.7435
    }
  ],
  "needs_human": false,
  "escalation_reasons": [],
  "retrieval_attempts": 1,
  "final_response": "If the mobile app crashes or freezes, update the app from the app store, restart the phone and clear the app cache. If the problem continues, reinstall the app and send the device model and app version to technical support. The website remains available while troubleshooting the mobile app. [KB-TEC-APP]",
  "action": "simulated_reply",
  "review": null,
  "warnings": []
}
~~~

The approval demo is recorded in [samples/approval-paused.json](samples/approval-paused.json) and [samples/approval-resumed.json](samples/approval-resumed.json); the second response was received after restarting the app container. [samples/stream.txt](samples/stream.txt) is a captured stream.

## Run the app without Docker

You still need PostgreSQL with pgvector, for example just the database from Compose:

~~~bash
cd projects/support-triage
docker compose up -d --wait db
uv sync --locked
uv run --locked python ingest.py
uv run --locked uvicorn triage.api:app --reload
~~~

Set `DATABASE_URL` to use your own PostgreSQL server. The database user must be allowed to create the `vector` extension, or an administrator can create it beforehand.

## LLM modes

| Configuration | Response `mode` | Behavior |
|---|---|---|
| No `GROQ_API_KEY` (default), or `LLM_MODE=offline` | `offline` | Deterministic keyword rules supported by retrieved documents; suggestions quote the best matching policy |
| `GROQ_API_KEY` set | `groq` | Groq `openai/gpt-oss-20b` through `langchain-groq`; set `GROQ_MODEL=openai/gpt-oss-120b` to use the larger open model |
| Groq call fails or returns invalid citations | `groq_fallback` | Falls back to offline reasoning, adds a warning and escalates the ticket |

Embeddings always run locally on CPU with the open-weight `BAAI/bge-small-en-v1.5` model (384 dimensions) via FastEmbed.

## Build it yourself

Use this project as a starter: run it once with the steps above, then work on your own branch and rewrite one part at a time, following the spec's order of build.

1. **Start the stack:** read [docker-compose.yml](docker-compose.yml), [Dockerfile](Dockerfile), [.env.example](.env.example) and the health check in [triage/api.py](triage/api.py). Confirm that `/health` responds.
2. **Load data:** inspect [data/](data/), then rewrite part of [ingest.py](ingest.py) or add a synthetic article. See [triage/store.py](triage/store.py) for embeddings, storage and filtered search.
3. **Build the graph:** read [triage/graph.py](triage/graph.py) and [triage/reasoning.py](triage/reasoning.py). Try reimplementing retrieve → classify → suggest, then compare with the existing grading, routing and retry steps.
4. **Serve it:** read [triage/api.py](triage/api.py), [triage/models.py](triage/models.py) and [triage/service.py](triage/service.py). Change a response field and check both `/triage` and `/triage/stream`.
5. **Evaluate:** run [eval.py](eval.py) on [data/eval_tickets.json](data/eval_tickets.json) with `--output-dir` so the committed baseline stays unchanged. Compare your numbers with the spec targets.
6. **Add Project 2:** read the approval node in [triage/graph.py](triage/graph.py), the checkpointer setup in [triage/runtime.py](triage/runtime.py), and `/resume` in [triage/api.py](triage/api.py). Restart the app while a ticket is pending and resume it.
7. **Check your work:** run the [tests](#tests) after each step and complete the [Definition of Done](#definition-of-done).

## Architecture

~~~mermaid
flowchart TD
    Data["data/kb_articles.json + data/past_tickets.json"] --> Ingest["ingest.py"]
    Ingest --> Store
    Client["Client"] --> API["triage/api.py: FastAPI"]
    API --> Service["triage/service.py: locks, idempotency, tracing"]
    Service --> Graph["triage/graph.py: LangGraph"]
    Graph --> Store["triage/store.py: FastEmbed + PostgresStore"]
    Store --> DB[("PostgreSQL + pgvector")]
    Service --> CP["PostgresSaver checkpoints"]
    CP --> DB
    Graph --> Reason["triage/reasoning.py: Groq or offline rules"]
    Eval["eval.py"] --> Graph
~~~

### Graph

~~~mermaid
flowchart TD
    Start --> retrieve
    retrieve --> grade
    grade -->|"poor match, first attempt"| rewrite
    rewrite --> retrieve
    grade -->|"relevant or retry used"| classify
    classify --> route
    route --> suggest
    suggest --> decide
    decide -->|"escalated and hitl=true"| human_approval
    decide -->|"otherwise"| finalize
    human_approval -->|"POST /resume"| finalize
    finalize --> End
~~~

- **retrieve / grade / rewrite:** retrieves three policies and one similar past ticket, with optional `category_filter` and `severity_filter`. If no policy reaches `RELEVANCE_THRESHOLD` (cosine similarity 0.55), the query is rewritten and retrieval runs once more.
- **classify:** billing, technical, account, shipping, returns or other.
- **route:** sets priority and the destination queue, and detects refunds, security issues, privacy requests, outages and prompt-injection attempts.
- **suggest:** writes a resolution and cites only retrieved documents. Groq output with missing or unknown citations is replaced by the offline suggestion.
- **decide:** escalates on confidence below `CONFIDENCE_THRESHOLD` (0.70), unknown category, no relevant knowledge, high priority, risk signals or model fallback. Offline confidence is a heuristic score, not a calibrated probability.
- **human_approval:** Project 2 only. Calls LangGraph `interrupt()`; `PostgresSaver` stores the state, and `POST /resume` continues the same thread with `Command(resume=...)`.
- **finalize:** records a simulated result. In Project 1, an escalated ticket ends as `escalated` without a final customer reply.

System prompts are zero-shot: they contain no example tickets. The evaluation tickets are stored separately and are never ingested.

Set `HITL_DEFAULT=true` to make Project 2 the default for every request. Both workflows share one graph.

This project adapts existing examples: confidence-based review from [langgraph-support-interview](../../examples/langgraph-support-interview/support_demo.py), refund routing from [crewai-support-triage](../../examples/crewai-support-triage/langgraph_version.py), the interrupt and idempotency patterns from [production patterns](../../examples/production-patterns/README.md), and PostgreSQL checkpointing from [review-gaps](../../examples/review-gaps/langgraph_postgres_checkpointer.py).

Streaming uses LangGraph `stream_mode=["updates", "messages"]`. Events are `start`, `step`, `message`, `interrupt`, `final` and `error`. Groq streams generated tokens; offline mode emits the complete templated suggestion as one message. Treat the `final` event as authoritative, especially if a Groq failure occurs mid-stream.

## Evaluation

~~~bash
# Inside Docker
docker compose exec app python eval.py --mode offline

# Locally, against PostgreSQL
uv run --locked python eval.py --mode offline

# Locally, without a database
uv run --locked python eval.py --mode offline --store memory --output-dir /tmp/triage-eval

# Requires GROQ_API_KEY
uv run --locked python eval.py --mode groq
~~~

The script prints a report and writes Markdown and JSON files to `results/`. Use `--output-dir` to keep the committed baseline unchanged. If any Groq call falls back to offline reasoning, a Groq evaluation exits with an error and writes no results.

The labeled set, [data/eval_tickets.json](data/eval_tickets.json), has 36 synthetic tickets: 34 answerable questions and 2 unrelated or vague ones.

### Recorded results

**Offline mode — 2 January 2027, 02:42 IST (1 January 2027, 21:12 UTC)**, run in the Docker app container against PostgreSQL/pgvector. Full report: [results/offline-postgres.md](results/offline-postgres.md) and [results/offline-postgres.json](results/offline-postgres.json).

| Metric | Offline | Spec target | Status |
|---|---:|---:|---|
| Classification accuracy | 0.9444 (34/36) | ≥ 0.70 | Pass |
| Macro-F1 | 0.9293 | — | — |
| Retrieval Hit@1 | 0.8824 | — | — |
| Retrieval Hit@3 | 0.9412 (32/34) | ≥ 0.60 | Pass |
| Retrieval MRR@3 | 0.9118 | — | — |
| Escalation precision | 0.8182 (9/11) | — | — |
| Escalation recall | 1.0000 (9/9) | — | — |
| Expected key facts present | 1.0000 (21/21) | — | — |
| Latency, mean / p50 / p95 | 17.87 / 15.17 / 29.12 ms | — | — |

The spec accepts either of its two targets; offline mode meets both on this set.

**Groq mode — not run (as of 2 January 2027).** No `GROQ_API_KEY` was available, so there are no Groq numbers. The Groq code path is covered only by tests with a mock model.

Limitations of this evaluation:

- The knowledge base, rules and evaluation tickets were written together for this small synthetic project. The evaluation tickets are separate, but these scores are likely to be much higher than on real customer tickets.
- Two answerable tickets were misclassified (EV-006, a duplicate-charge paraphrase, and EV-012, an app-crash paraphrase). Both were escalated as low-confidence or unknown cases, which is why escalation precision is below 1.
- EV-012 and the prompt-injection ticket EV-034 missed the expected policy in the top three.
- The first retrieval and the final retrieval had the same Hit@3 (0.9412), so this set does not show a retrieval gain from the corrective rewrite.
- Latency measures the graph after the embedding model is loaded; it excludes HTTP overhead.

## LangSmith

Tracing is off by default. To trace synthetic requests, set these in `.env`:

~~~dotenv
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your-key
LANGSMITH_PROJECT=synthetic-support-triage
~~~

Only requests that include `"synthetic": true` are traced. Each trace is a graph run with child runs for retrieval, grading, classification, routing, suggestion and the escalation decision.

Create a LangSmith dataset and experiment with custom evaluators:

~~~bash
uv run --locked python eval.py --mode offline --langsmith --output-dir /tmp/triage-eval
~~~

The evaluator uploads only a dataset marked synthetic and refuses to run against an existing LangSmith dataset whose contents differ. Live LangSmith tracing and experiments have not been run because no LangSmith key was available; the upload logic was tested with a mock client.

## Tests

~~~bash
cd projects/support-triage
uv sync --locked

# Unit tests: offline, no Docker, no model download
uv run --locked python -m pytest -m "not integration"

# Create a separate database for integration tests.
# WARNING: integration tests erase every table in this database before each test.
docker compose exec db createdb -U triage support_test

# macOS / Linux
TEST_DATABASE_URL=postgresql://triage:triage@localhost:55432/support_test uv run --locked python -m pytest

# Windows PowerShell
$env:TEST_DATABASE_URL="postgresql://triage:triage@localhost:55432/support_test"
uv run --locked python -m pytest
~~~

Integration tests are skipped when `TEST_DATABASE_URL` is unset, and they refuse to run unless the database name ends in `_test`. The full suite takes a few seconds once the embedding model is cached; the restart test downloads that model if needed.

`test_approval_survives_real_process_restart` starts a uvicorn process, pauses two tickets, forcibly kills the process, starts a new one, checks that both tickets are still pending, and then approves one and rejects the other. It uses real embeddings and a real PostgreSQL database.

## Definition of Done

| Spec requirement | Status | Evidence |
|---|---|---|
| Compose with PostgreSQL + pgvector, and a Dockerfile | [x] | Images built and the default Compose configuration ran in Docker. The build machine's firewall initially blocked traffic between containers; a temporary rule for this test network allowed the default configuration to run. |
| Health check | [x] | `GET /health` returned 200, returned 503 when the database container was stopped, and recovered after it restarted. |
| Ingest knowledge base and past tickets with category and severity metadata | [x] | 20 policies and 6 past tickets; repeated ingestion and metadata filters are tested. |
| Retrieve, classify, suggest, return citations | [x] | Captured response above and unit tests. |
| `POST /triage` and `POST /triage/stream` | [x] | Both ran against Docker; streaming captures are in `samples/`. |
| Evaluation on 20–50 labeled tickets with real numbers | [x] | 36 tickets; offline results recorded above. |
| Classification accuracy ≥ 0.70 or retrieval Hit@3 ≥ 0.60 | [x] | Offline: 0.9444 and 0.9412. Groq not measured. |
| LangSmith tracing of `/triage` | [ ] Not verified live | Implemented; tests check that only synthetic requests enable tracing. |
| LangSmith dataset and `client.evaluate` experiment | [ ] Not verified live | Implemented; tested with a mock client only. |
| Synthetic data only | [x] | Bundled files are marked synthetic; tracing and upload require that marker. |
| README with architecture, setup and sample request/response | [x] | This file. |
| Screenshot or demo recording | [ ] Not captured | Captured JSON and streaming transcripts are provided instead. |
| Project 2: interrupt on high-risk or low-confidence cases | [x] | Unit and integration tests. |
| Project 2: durable checkpointer and approve/reject resume | [x] | PostgreSQL checkpoints; tested both decisions. |
| Project 2: survives a process restart | [x] | Automated test kills and restarts uvicorn; the Docker app container was also restarted while a ticket was pending. |
| Able to explain design choices in an interview | [ ] Learner check | See the design notes below. |

## Differences from the spec

- **Model:** the spec names `gpt-4o-mini` "or equivalent small model". This project uses the open-weight `openai/gpt-oss-20b` on Groq, plus a deterministic offline fallback.
- **Synthetic-data flag:** API requests default to `synthetic=false`, which disables tracing for that request. Send `synthetic=true` to record a trace.

## Design notes for interviews

- **Exact vector search:** queries scan the filtered rows exactly. This gives stable results on a tiny corpus. An HNSW index is also created; a much larger knowledge base should use an index-friendly query and recheck filtered recall.
- **Rules keep control of escalation:** the LLM can raise priority, but deterministic checks for refunds, security, privacy and prompt injection still apply whichever mode runs.
- **Separate pause node:** LangGraph reruns an interrupted node from its beginning when the run resumes, so the approval node contains only the `interrupt()` call.
- **Concurrency:** PostgreSQL advisory locks prevent two requests from processing the same ticket at once, including across multiple app processes. A concurrent request receives HTTP 409.
- **Privacy by default:** tracing must be enabled both globally and per request.
