# 23 AI Engineering Concepts Every Developer Should Know in 2027

Cheat-sheet style overview (adapted from @BinaryCoder101 visual series). Most of these are already covered in depth in this path; this note gives a single checklist and highlights a few that sit more at the edges of the current curriculum.

Example used throughout: customer asks “Can I still return order #4127?”

---

## Model basics — How does it reply?

1. **Tokens** — Text is split into tokens. Context limits and prices are counted in tokens. Count with the exact model’s tokenizer; do not count words.
2. **Transformer** — Attention lets each token look back and weight what matters. Models predict likely text; they do not look facts up.
3. **Context Window** — Shared budget for instructions, tools, history, documents, and the reply. Put key facts at the edges; summarise old turns; store durable facts outside the window.
4. **Hallucination** — Confident but false answers. Give the model facts + an explicit “I don’t know” exit. Check dates, prices, and rules against the source.
5. **Structured Outputs** — Force a schema (JSON / Pydantic) so code can act on the reply. The shape is guaranteed; the facts are not — still validate.

**Already covered:** Foundations, structured outputs notes, vocabulary notes.

---

## Finding facts — What is the return policy?

6. **Embeddings** — Turn text into vectors so similar meaning scores high (cosine). Use the same model for questions and documents.
7. **Vector Database** — Store embeddings + metadata. Exact search is precise but slow; HNSW is faster but approximate. Always filter (year, company, etc.).
8. **Chunking** — Split documents so each chunk is self-contained. Prefer section/heading boundaries + small overlap over fixed character cuts. Add contextual headers.
9. **Hybrid Search** — Dense + keyword (BM25), merged with Reciprocal Rank Fusion, then optional rerank. Catches both meaning and exact codes/IDs.
10. **RAG** — Retrieve relevant chunks, put them in the prompt, generate with citations. Facts stay fresh without retraining. When wrong, inspect retrieval first.

**Already covered:** Stage 4, production RAG pipeline, hybrid RAG notes, latency optimization, chunking notes.

---

## Taking action — When did the order arrive?

11. **Tool Calling** — Model returns a function name + arguments; your code decides whether to run it. Validate inputs and require human approval for irreversible actions.
12. **MCP** — Standard way to expose tools, resources, and prompts. One server, many clients. Host stays in control.
13. **The Agent Loop** — Decide → Act → Observe → repeat until done or limit. Prefer a fixed workflow when steps are known. Always set step, time, and cost limits.
14. **Agentic RAG** — Agent decides what to search, grades results, and searches again if needed. Cap the number of rounds.
15. **Multi-Agent Systems** — Lead agent splits work to specialists with their own context. Useful when parts are independent; costs more tokens.

**Already covered:** Stages 3, 6, 7; 9 concepts note; multi-agent patterns; MCP guides.

---

## Choosing a model — Is a smaller one enough?

16. **Fine-Tuning** — Continue training (often LoRA) on your examples to shape style or format. Good for behaviour, not for facts that change (use RAG for those). Own the version, evals, and retraining cost.
17. **Small Language Models (SLMs)** — Far fewer parameters, much cheaper to serve. Route easy/narrow tasks to the small model; keep a large model for hard ones.
18. **Edge Inference** — Run the model on the device (phone, etc.). Quantization (e.g. 4-bit) shrinks size. Useful for private or offline work; split hard/live data to a server.

**Less emphasised in the current path** — useful interview additions when discussing cost, latency, or privacy trade-offs.

---

## Running it safely — Can we trust the answer?

19. **Evals** — Fixed set of real cases with known good answers. Compare case-by-case before/after changes. Run multiple times because answers vary. Start with 20–50 cases from real failures.
20. **LLM as a Judge** — Use a stronger model to score open-ended outputs against a rubric. Calibrate against human labels; watch for bias.
21. **Prompt Injection** — Malicious instructions hidden in user input or tool output. Treat tool results as untrusted; separate instructions from data; use least-privilege tools.
22. **Tracing** — Record every step (prompt, tool calls, latency, tokens). Essential for debugging agent loops and RAG failures.
23. **LLMOps** — The operational layer: versioning prompts/models, monitoring, evals in CI, cost controls, rollback, and incident response.

**Already covered:** RAGAS, LangSmith tracing, HITL, production reliability patterns. Prompt injection and LLMOps are good to keep explicit.

---

## How to use this list

- Treat it as an interview checklist and mental model.
- For any concept marked “already covered”, go to the corresponding stage or reference note for depth.
- When designing a system, walk the categories: model basics → finding facts → taking action → choosing a model → running it safely.

Cross-links: [9-AGENTIC-AI-CONCEPTS.md](9-AGENTIC-AI-CONCEPTS.md), [5-LAYERS-AI-ENGINEERING.md](5-LAYERS-AI-ENGINEERING.md), [CONCEPTS.md](../CONCEPTS.md), production RAG and MCP guides.

---

*Source: visual series by @BinaryCoder101 (23 AI engineering concepts, 2027 cheat sheet). Adapted for the agentic learning path.*
