# TCS Applied AI Engineer — Interview Questions

Reported questions from a TCS Applied AI Engineer technical interview (not official). Practice out loud and link answers back to the relevant modules in this repo.

**Source**: Public interview experience shared for an Applied AI Engineer role.

---

## Round 1 — Technical (45 min)

### 1. Explain the complete Transformer architecture and Self-Attention mechanism.

**Answer**: Encoder-decoder (original) or decoder-only (GPT-style). Core is multi-head self-attention:

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$

Each token attends to every other token in parallel. Residual connections + LayerNorm around attention and feed-forward blocks. Positional encodings inject order. See [lear_deepintodl TRANSFORMERS_IN_DEPTH](https://github.com/yash9614/lear_deepintodl/blob/main/Krish_Naik_Bootcamp_DL/TRANSFORMERS_IN_DEPTH.md) if needed.

### 2. What is the difference between RAG and Fine-tuning?

| | RAG | Fine-tuning |
|---|-----|-------------|
| Knowledge update | Change documents, re-index | Retrain model |
| Cost | Lower (inference-time retrieval) | Higher (training) |
| Hallucination control | Grounded in retrieved context | Can still hallucinate |
| Best for | Dynamic / private knowledge | Style, format, domain reasoning |

Often combined: fine-tune for style + RAG for facts.

### 3. Explain different chunking strategies and their use cases.

- **Fixed-size** (token/character): simple, may cut mid-sentence.
- **Sentence / paragraph**: better semantic boundaries.
- **Semantic chunking**: embed and split on similarity drops.
- **Parent-child / hierarchical**: small chunks for retrieval, larger parent for context.
- **Document-structure aware**: respect headings, tables, code blocks.

Choose based on document type and retrieval quality. See [04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md](../04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md).

### 4. How do you manage conversation state in LangGraph?

Use a typed `State` (TypedDict / Pydantic). Messages usually use an `add_messages` reducer. Persist with a checkpointer (SQLite, Postgres, Redis). Thread ID isolates conversations. See [02-langgraph-basics/CONVERSATION-MEMORY-AND-STATE-SCHEMAS.md](../02-langgraph-basics/CONVERSATION-MEMORY-AND-STATE-SCHEMAS.md).

**Why declare state explicitly.** State is the shared data structure that every node reads; each node returns a partial update, and LangGraph merges it into the current state. By default a field is overwritten, while a reducer such as `add_messages` combines updates, including writes from parallel nodes. Declaring the fields and their update rules makes the workflow predictable, testable and inspectable, and it lets a checkpointer save and restore the workflow. For example, a support graph can keep `messages`, `intent`, `order_id` and `draft` as separate fields, so routing reads `intent` directly instead of asking the model to rediscover it from the chat history. Reset per-turn fields when a new message starts on an existing thread, and keep authenticated identity in runtime context rather than letting the model set it.

### 5. How would you implement authentication in FastAPI?

- OAuth2 / JWT via `fastapi.security`.
- API keys for internal services.
- Dependency injection (`Depends`) for protected routes.
- Role-based checks on top of authentication.

Common pattern: issue JWT on login, validate on every protected endpoint.

### 6. What are Top-K and Top-P sampling?

- **Top-K**: sample only from the K highest-probability tokens.
- **Top-P (nucleus)**: sample from the smallest set of tokens whose cumulative probability ≥ P.

Both reduce low-probability (often nonsensical) tokens. Top-P adapts to the distribution; Top-K is fixed.

### 7. How do you handle restricted and unrestricted queries in an enterprise RAG application?

- **Access control**: filter documents by user permissions before or during retrieval (metadata filters, separate indexes, or post-retrieval filtering).
- **Query classification**: route restricted queries to a narrower corpus or require additional authorization.
- **Audit logging**: record who queried what.
- **Guardrails**: reject or escalate queries outside policy.

See [04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md](../04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md).

### 8. How do you evaluate retrieval quality?

- **Offline**: Recall@K, Precision@K, MRR, NDCG against labeled relevant documents.
- **RAG-specific**: RAGAS (faithfulness, answer relevance, context precision/recall).
- **Online**: user feedback, citation click-through, human evaluation samples.

See [04-agentic-rag/PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md](../04-agentic-rag/PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md).

---

## Round 2 — Advanced Technical + Coding

### 9. LangChain vs LangGraph — When would you choose each?

- **LangChain**: chains, simple agents, quick prototypes, LCEL composition.
- **LangGraph**: stateful workflows, cycles, branching, human-in-the-loop, multi-agent, durable execution. Prefer when control flow is non-linear or you need persistence.

**Expanded answer.** A simple sequence such as `prompt | model | parser` passes the output of each step to the next. An agent loop needs to repeat steps until a condition is met, choose a branch from intermediate results, and sometimes stop for hours while a human reviews the case. LangGraph makes this control flow explicit with shared state, conditional and cyclic edges, and checkpoints that support pausing with `interrupt()` and resuming later. LCEL can express some branching with tools such as `RunnableBranch`, and a developer can write a custom loop, so the difference is mainly about building and controlling stateful workflows. In LangChain 1.x, `create_agent` itself runs on LangGraph and already provides a tool loop, checkpoints and human-in-the-loop middleware. Use a fixed pipeline for a predictable transformation, `create_agent` for a standard tool-using agent, and a custom LangGraph graph when you need control over the nodes and routing.

### 10. How do you design an Agentic AI workflow with conditional execution and loops?

LangGraph: nodes + conditional edges. Loop by routing back to an earlier node (with a max-iteration guard). Use `Command` for explicit control flow. Example: agent → tool → check result → loop or finish. See [02-langgraph-basics/examples](../02-langgraph-basics/examples).

### 11. How would you build a RAG system that retrieves information from Excel files and related documents?

- Parse Excel (pandas / openpyxl) into structured text or tables.
- Chunk tables carefully (row groups or sheet-level summaries).
- Embed and index alongside other documents.
- Optionally keep structured data in SQL and use a hybrid retriever (SQL tool + vector search).
- Metadata: sheet name, row range, source file.

### 12. How do you handle frequently updated documents in vector databases?

- Incremental upsert by document ID.
- Soft-delete or versioning of chunks.
- Change detection (hash, timestamp, webhook) to re-index only changed files.
- Background job for re-embedding.
- Avoid full re-index on every change.

### 13. How do you prevent hallucinations in LLM applications?

- Ground in retrieved context (RAG) and instruct the model to cite or refuse.
- Use structured output / constrained decoding where possible.
- Add a verification step (second LLM or rule-based check).
- Monitor faithfulness metrics (RAGAS).
- For critical domains: human review or high-confidence thresholds.

### 14. Explain MCP and its role in Agentic AI.

Model Context Protocol: standardized way for agents to discover and call tools, resources, and prompts exposed by servers. Decouples the agent from individual tool implementations. Enables reusable tool servers across agents. See [07-mcp-integration](../07-mcp-integration).

### 15. How do you optimize latency and scalability in GenAI applications?

- Streaming responses.
- Caching (exact and semantic) for repeated queries.
- Smaller / distilled models for routing or simple tasks.
- Parallel tool calls where independent.
- Connection pooling, async endpoints.
- Rate limiting and backpressure.
- Model routing (cheap model first, escalate when needed).

### 16. How would you monitor and evaluate an AI application in production?

- Tracing (LangSmith, OpenTelemetry): latency, token usage, tool calls, errors.
- Quality metrics: retrieval scores, faithfulness, user feedback.
- Cost tracking per request / user.
- Alerts on error rate, latency p95/p99, cost spikes.
- Periodic offline evaluation on a golden set.

---

## Quick mapping to this repo

| Question theme | Module |
|----------------|--------|
| Transformers / attention | External: lear_deepintodl |
| Chunking, RAG evaluation, enterprise RAG | [04-agentic-rag](../04-agentic-rag) |
| LangGraph state, conditionals, loops | [02-langgraph-basics](../02-langgraph-basics) |
| Agents, tools | [03-react-and-tool-calling](../03-react-and-tool-calling) |
| MCP | [07-mcp-integration](../07-mcp-integration) |
| Production / monitoring | [reference](../reference), [06-workflows-and-routing](../06-workflows-and-routing) |

---

Last updated: 2026-12-26
