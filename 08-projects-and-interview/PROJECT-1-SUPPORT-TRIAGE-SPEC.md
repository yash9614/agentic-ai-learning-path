# Project 1 Spec — Support-Ticket Triage Agent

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
- You can explain every major design choice in an interview
