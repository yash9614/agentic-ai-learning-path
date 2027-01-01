# Project 1 Spec — Support-Ticket Triage Agent

**Implementation:** [projects/support-triage/](../projects/support-triage/README.md) — see its Definition of Done for what has been verified.

## Goal
A deployable LangGraph agent that triages support tickets using a RAG knowledge base.  
Demonstrates the target stack and leverages support-domain experience.

## Architecture

```mermaid
flowchart TD
    User[User / Ticket] --> API[FastAPI /triage]
    API --> Agent[LangGraph Agent]
    Agent --> Retriever[pgvector Retriever]
    Retriever --> KB[(Knowledge Base)]
    Agent --> Classifier[Classify + Suggest]
    Classifier --> Response[Resolution suggestion + citations]
```

## Required Components

1. **Knowledge base**
   - Postgres + pgvector
   - Ingest script for sample tickets / policies
   - Metadata (category, severity) for filtering

2. **LangGraph agent**
   - Retrieve relevant policy / past tickets
   - Classify (billing, technical, account, etc.)
   - Suggest resolution or next action
   - Return citations

3. **FastAPI**
   - `POST /triage` — synchronous
   - `POST /triage/stream` — streaming (messages mode)
   - Health check

4. **Docker**
   - `Dockerfile` for the app
   - `docker-compose.yml` with Postgres (pgvector image) + app
   - `.env.example` with required keys

5. **Evaluation**
   - Small labeled set (20–50 tickets)
   - Script that reports at least one real metric (classification accuracy or retrieval Hit@K / MRR)
   - Results committed or shown in README
   - **LangSmith tracing** of `/triage` runs (project, traces, runs for retrieval, classification and suggestion)
   - **LangSmith eval run**: upload the labeled set as a dataset and run `client.evaluate(...)` with custom evaluators to create an experiment
   - **Synthetic data only** in traces and datasets, so no real customer data reaches LangSmith (see the [LangSmith RAG demo](../examples/langsmith-rag-eval/README.md))

6. **Proof**
   - README with architecture, setup, sample request/response
   - Screenshots or short demo recording
   - Eval numbers

## Out of Scope for v1
- Full auth system
- Multi-agent supervisor
- Production monitoring

## Success Criteria
- `docker compose up` works
- `/triage` returns a sensible classification + suggestion with citations
- Eval script prints numbers
- LangSmith shows traces for `/triage` requests, and one `client.evaluate` experiment over the labeled dataset is recorded (synthetic data only)
- You can explain every major design choice in an interview

---

## Decisions (filled)

**Data source:** Do **not** use any Amazon-internal tickets. Use a public customer-support dataset (e.g. a Hugging Face support/ticket dataset) or generate 30–50 synthetic tickets. Label them yourself for category and expected key facts.

**Model:** `gpt-4o-mini` (or equivalent small model) for classify + suggest. Keep it cheap and fast.

**Eval targets (v1):**
- Classification accuracy ≥ 0.7 on the labeled set, or
- Retrieval Hit@3 ≥ 0.6 if the main metric is retrieval
Report the actual number in the README either way.

**Timeline:** Aim to have `docker compose up` + `/triage` + eval numbers by mid-January (supports the 6-month gate).

**Order of build:**
1. compose with pgvector + FastAPI health
2. data + ingest
3. retrieve → classify → suggest graph on `/triage`
4. 30-ticket eval with real numbers
5. `/triage/stream` + README with screenshots
