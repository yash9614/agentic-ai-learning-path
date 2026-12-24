# Layered Guardrails, LLM Gateways (LiteLLM) & Bootcamp Production Blueprints

> Synthesized from `langchain_guardrails_crash_course.ipynb`, `llm_gateway_tutorial.ipynb`, `3-Debugging/`, `bloggeneration/`, `ainewsagentic/`, and `endtoendproject/` across both bootcamp dumps.

---

## 1. Layered Guardrails Architecture (`langchain_guardrails_crash_course.ipynb`)

Production AI systems never rely on a single prompt instruction for safety. Combine **two complementary layers**—fast deterministic checks first, model-based checks second:

| Layer | Examples | Latency & Cost | Best For |
|-------|----------|----------------|----------|
| **Deterministic Guardrails** | Regex PII & API-key scrubbing, banned keyword lists (`ContentFilterMiddleware`), JSON/Pydantic schema validation, max token/length limits, tool allowlists | < 1 ms, $0, 100% predictable | PII/secrets, compliance blocklists, SQL/tool safety, output format enforcement |
| **Model-Based Guardrails** | Lightweight judge LLM (`llama-3.1-8b-instant` / `Llama-Guard-3`) checking toxicity, prompt injection, off-topic drift, or groundedness | 50–300 ms, low token cost | Nuanced semantic policy violations, jailbreak attempts, hallucination checks |
| **Human-in-the-Loop (HITL)** | Interrupt before destructive or external tools (`send_email`, `delete_records`) | Human latency | Irreversible actions, financial approvals, external comms |

### LangChain Agent Middleware Stack
In `langchain_guardrails_crash_course.ipynb`, guardrails attach cleanly as composable middleware around `create_agent`:
- **`PIIMiddleware`**: redacts or blocks emails, SSNs, credit cards, and API keys before messages reach the LLM or logs.
- **`ContentFilterMiddleware(AgentMiddleware)`**: custom deterministic filter rejecting banned keywords/injection phrases before model execution.
- **Tool-Level Gating**: read-only tools (`customer_lookup`, `search_web`) execute automatically; write/external tools (`send_email`, `delete_records`) trigger HITL approval.

---

## 2. LLM Gateway with LiteLLM (`llm_gateway_tutorial.ipynb`)

Calling provider SDKs directly scatters API keys, retry logic, cost tracking, and model names across every microservice. An **LLM Gateway** sits as one unified control plane between your apps/agents and all model providers:

```mermaid
flowchart LR
    APP["Agents / RAG Apps<br/>(LangGraph, FastAPI, CLI)"] --> GW["LLM Gateway (LiteLLM)<br/>1. PII Input Guardrail<br/>2. Task Complexity Router<br/>3. Rate Limit & Budget Cap<br/>4. Observability Callbacks"]
    GW -- "Simple / Fast" --> P1["Groq: llama-3.1-8b-instant"]
    GW -- "Complex / Reasoning" --> P2["Groq: llama-3.3-70b-versatile"]
    GW -- "Fallback 1 (Outage / 429)" --> P3["Hugging Face / OpenRouter"]
    GW -- "Fallback 2 (Offline)" --> P4["Local Ollama: llama3.2"]
    GW --> LOG[("Success/Failure Logs<br/>Latency, Tokens, Cost")]
```

### Four Core Gateway Patterns from `llm_gateway_tutorial.ipynb`

1. **Unified Provider Interface:** Call `litellm.completion(model="groq/llama-3.3-70b-versatile", messages=...)` or `model="ollama/llama3.2"` with identical request/response shapes.
2. **Automatic Fallback Chains (`call_with_fallbacks`):** If the primary provider returns HTTP 429 (rate limit) or 503 (outage), automatically fall through `["groq/llama-3.3-70b-versatile", "groq/llama-3.1-8b-instant", "ollama/llama3.2"]`.
3. **Complexity-Based Routing (`classify_task` $\to$ `smart_chat`):** Route simple FAQs/classification to a small fast model (~10$\times$ cheaper & faster) and reserve large reasoning models for complex synthesis.
4. **Centralized Guardrails & Observability:** Attach `pii_input_guardrail` (raising `GuardrailViolation` on secrets/SSNs) plus `log_success` / `log_failure` callbacks to measure P95 latency, token burn, and error rates in one place.

---

## 3. Bootcamp End-to-End App Blueprints

Across both dumps, four clean modular layouts show how to move from notebooks to deployable Python services:

| Project Folder | Stack & Architecture | Key Production Takeaway |
|----------------|----------------------|-------------------------|
| **`bloggeneration/`** | FastAPI (`app.py`) + LangGraph (`src/graphs/graph_builder.py`, `src/nodes/blog_node.py`, `src/states/blogstate.py`, `src/llms/groqllm.py`) + `langgraph.json` | Clean separation of `states/`, `nodes/`, `graphs/`, and `llms/` (already wired for **Groq**!) |
| **`3-Debugging/`** | `langgraph.json` + `openai_agent.py` + LangGraph Studio / LangSmith | Export your compiled `graph` in `langgraph.json` to visually inspect state transitions, checkpoints, and token latencies in LangGraph Studio + LangSmith |
| **`endtoendproject/`** | Modular RAG (`src/config/`, `src/document_ingestion/`, `src/vectorstore/`, `src/state/`, `src/node/reactnode.py`, `src/graph_builder/`) + `streamlit_app.py` | Decouple ingestion, vector store, graph nodes, and UI so the same RAG graph serves Streamlit, FastAPI, or CLI |
| **`ainewsagentic/`** | Multi-step news research & summarization LangGraph app | Structured fetch $\to$ filter $\to$ summarize $\to$ format pipeline with deterministic state transitions |

---

## Verification

Run `python3 scripts/verify_advanced_rag_patterns.py` to test the deterministic guardrail filter, `GuardrailViolation` enforcement, complexity router, and automatic fallback chain offline.

---

## Code lab: LiteLLM fallback chain

A runnable open-weight fallback chain (Groq primary → smaller Groq model → local Ollama) is in [`examples/production-patterns/litellm_fallback_chain.py`](../examples/production-patterns/litellm_fallback_chain.py), with the snippet explained in [LLM Observability, section 11.5](LLM-OBSERVABILITY-TRACING-AND-MONITORING.md#115-litellm-fallback-chain-across-open-weight-providers).
