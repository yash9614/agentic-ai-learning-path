# Priority Projects (Only Two)

Cut from ~28 “must-do” items. These two are the ones that move the 6-month checkpoint.

**Runnable implementation:** [projects/support-triage/](projects/support-triage/README.md) — both projects, with Docker Compose, evaluation and a recorded verification checklist.

---

## Project 1 — Support-Ticket Triage Agent

**Why this one:** Uses your Amazon support background. Hiring managers can see domain relevance.

**Stack:** LangGraph + RAG (pgvector) + FastAPI + Docker + eval script

**Must include:**
- Ingest support tickets / knowledge base into pgvector
- LangGraph agent that classifies and suggests resolution (or retrieves relevant policy)
- FastAPI endpoint (`/triage` and `/triage/stream`)
- Dockerfile + docker-compose (Postgres + app)
- Eval script that reports real numbers (e.g. classification accuracy or retrieval Hit@K on a small labeled set)
- LangSmith tracing of `/triage` and one eval run (labeled dataset + `client.evaluate` experiment), using synthetic data only
- README with architecture diagram, how to run, and sample outputs / screenshots

**Spec:** [08-projects-and-interview/PROJECT-1-SUPPORT-TRIAGE-SPEC.md](08-projects-and-interview/PROJECT-1-SUPPORT-TRIAGE-SPEC.md)

---

## Project 2 — HITL Approval Variant

Same agent as Project 1, plus:
- Interrupt on high-risk or low-confidence cases
- Durable checkpointer (SQLite or Postgres)
- Resume endpoint so a human can approve / reject and the graph continues
- Proof that it survives a process restart

---

## Everything Else

Retired from the “must-do” list. Optional practice only after these two ship with proof (README + demo or screenshots + eval numbers).

---

## Supporting Patterns for Project 1
[08-projects-and-interview/PROJECT-1-PATTERNS-FROM-EXTERNAL-REPOS.md](08-projects-and-interview/PROJECT-1-PATTERNS-FROM-EXTERNAL-REPOS.md) — Corrective RAG, durable HITL, FastAPI shape, preprocessing, and streaming patterns pulled from the external repos specifically to help ship Project 1.

---

## Optional Next Ideas
[reference/ADDITIONAL-PROJECT-IDEAS-AND-CONCEPTS.md](reference/ADDITIONAL-PROJECT-IDEAS-AND-CONCEPTS.md) — extensions and concepts after the two priority projects.
