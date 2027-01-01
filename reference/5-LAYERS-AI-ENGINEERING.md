# AI Engineering in 5 Layers (2027)

Progression for data scientists (and others already building Python, ML models, SQL, and business automation) to become AI engineers.

Stop thinking about how AI can write your Python. Learn how to give AI access to the capabilities you already have.

---

## 1. Prompt Engineering (Instructions + Structured Outputs)

**Learn how to control what AI produces.** Define the task, constraints, output format, and examples.

**Skills:** Prompting, JSON, Pydantic

**Build:** An AI that generates executive summaries from sales data.

**In this path:** Structured outputs (Pydantic) appear early in foundations and LangGraph stages. See [12-structured-outputs](https://github.com/yash9614/makan_m/blob/main/learning-concepts/12-structured-outputs.md) cross-link pattern and Telusko structured output sessions.

---

## 2. Context Engineering (RAG + Memory)

**Learn how to give AI access to information it wasn’t trained on.** Company documents, databases, and business rules.

**Skills:** Embeddings, Vector Databases, RAG

**Build:** An AI analyst that answers questions about your company’s data.

**In this path:** Stage 4 (Agentic RAG) + production pipeline notes. Memory covered via checkpointers and stores.

---

## 3. Harness Engineering (AI Agents + Tools)

**Learn how to give AI the ability to execute your Python functions, query databases, and run machine learning models.**

**Skills:** Python, Tool Calling, MCP

**Build:** An AI agent that runs your sales forecasting models.

**In this path:** Stages 3 and 7 (tools, ReAct, MCP). Matches the Harness concept in [9-AGENTIC-AI-CONCEPTS.md](9-AGENTIC-AI-CONCEPTS.md).

---

## 4. Loop Engineering (Evaluation + Self-Correction)

**Learn how to make AI check its work, identify errors, and retry within limits you define.**

**Skills:** Evaluations, Validation, Retry Logic

**Build:** An AI data analyst that corrects its own SQL errors and validates the results.

**In this path:** Evaluation (RAGAS), HITL, retry patterns in LangGraph loops, and the reliability layer (limits, tests, pass rate).

---

## 5. Graph Engineering (Workflow Orchestration)

**Learn how to connect multiple AI agents and Python functions into an automated business workflow.**

**Skills:** LangGraph, State Management, Orchestration

**Build:** An AI system that pulls data, forecasts sales, investigates anomalies, and prepares a weekly report.

**In this path:** Stages 2, 6, and multi-agent patterns. Full LangGraph spine of the course.

---

## Why this fits data scientists

You already:
- Build Python functions
- Train machine learning models
- Work with SQL databases
- Automate business processes

The shift is giving AI controlled access to those capabilities (tools, RAG, orchestration) instead of only using AI as a coding assistant.

---

## Layer mapping to the learning path

| Layer | Primary stages / notes |
|-------|------------------------|
| 1. Prompt Engineering | Foundations + structured outputs |
| 2. Context Engineering | 04-agentic-rag + Memory |
| 3. Harness Engineering | 03-react-and-tool-calling + 07-mcp-integration |
| 4. Loop Engineering | Evaluation, HITL, retry loops |
| 5. Graph Engineering | 02-langgraph-basics + 06-workflows-and-routing |

Cross-links: [9-AGENTIC-AI-CONCEPTS.md](9-AGENTIC-AI-CONCEPTS.md), [CONCEPTS.md](../CONCEPTS.md), [ROADMAP.md](../ROADMAP.md).

---

*Added from the 5 Layers of AI Engineering (2027) framing for data scientists transitioning to AI engineering.*
