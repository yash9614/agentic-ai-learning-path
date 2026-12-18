# Agentic AI Interview & Debugging Questions

Crisp answers, trade-offs, and **Spot the Bug** scenarios drawn from real issues in the reference projects (`full-stack-ai-with-python` and `generative-ai-mastery/Materials` in [Nrish_Karik_SataDience](https://github.com/yash9614/Nrish_Karik_SataDience)). Related guides:

- [Building a Tool-Calling Agent from Scratch](../03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md)
- [LangGraph State, Routing & Checkpointing](../02-langgraph-basics/STATE-ROUTING-CHECKPOINTING.md)
- [Retrieval as a Tool & Queued RAG](../04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md)
- [Memory Agents, Voice Agents & Session State](../06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md)
- [Diagrams & Decision Matrices](DIAGRAMS-AND-DECISION-MATRICES.md)

## Part A — Interview Questions with Answers

### Agents & tool calling

**Q1. What makes a system an agent rather than a chain?**  
A chain follows a fixed sequence. An agent lets the model decide the next action — which tool to call, whether to continue, when to answer — based on observations. You still control limits, permissions and stopping conditions.

**Q2. Explain the START → PLAN → TOOL → OBSERVE → OUTPUT loop.**  
The user input is START. The model emits PLAN steps to reason, a TOOL step when it needs external data, your code runs the tool and appends an OBSERVE step with the result, and the loop repeats until OUTPUT. Structured outputs keep each step parseable.

**Q3. Why use structured outputs (Pydantic + `parse`) for agent steps?**  
They guarantee the response matches a schema, so you don't rely on the model producing valid JSON or write brittle parsers. Trade-off: provider/model support and a schema you must maintain.

**Q4. Prompted agent loop vs native tool calling?**  
A prompted loop asks for JSON steps and works with any model that follows the format, but you handle dispatch and validation. Native tool calling returns structured `tool_calls` with schema-validated arguments and supports parallel calls. LangGraph builds on native tool calling and adds state, checkpoints, streaming and HITL.

**Q5. How do you stop infinite agent loops?**  
Set a maximum step/recursion limit, add timeouts, detect repeated identical tool calls, and return a safe fallback answer when limits are hit.

**Q6. How should an agent handle tool errors?**  
Catch exceptions and return an error message as the observation, so the model can retry differently or explain the failure. Don't crash the loop or silently continue with empty results.

**Q7. Why is a `run_command` tool that executes arbitrary shell commands dangerous?**  
The model can be steered by prompt injection in user input or retrieved content to run destructive or data-leaking commands. Remove it, or restrict to an allowlist in a sandbox with human approval.

**Q8. Why avoid `eval` on tool-call arguments?**  
Arguments are model-generated text that can be influenced by untrusted input; `eval` would execute arbitrary Python. Use `json.loads` and validate with a schema.

### LangGraph

**Q9. What does the `add_messages` reducer do?**  
It appends new messages to the existing list and updates messages with the same id, instead of replacing state. Without a reducer, each node update would overwrite the conversation.

**Q10. What does a conditional edge function return?**  
The name (or names) of the next node(s). It reads state and decides the route, e.g. fallback model, tool node, or end.

**Q11. Why avoid mutating state inside nodes?**  
Returning a partial update lets LangGraph apply reducers and checkpoint consistently. In-place mutation can cause surprising results with parallel branches or replay.

**Q12. How does checkpointing give a chatbot memory?**  
State is saved after each step under a `thread_id`. The next invocation with the same `thread_id` loads previous messages. Different threads are separate conversations.

**Q13. `thread_id` vs `user_id`?**  
`thread_id` identifies one conversation (short-term memory). `user_id` identifies a person across conversations (long-term memory). One user can have many threads.

**Q14. What do LangGraph streaming modes give you?**  
`values` streams full state after each step, `updates` streams each node's output, `messages` streams LLM tokens, and `debug` gives detailed events. Use token streaming for chat UIs and updates for tracing.

### Memory

**Q15. How does a mem0-style long-term memory loop work?**  
Search memories relevant to the new message for a `user_id`, add them to the system prompt, generate a reply, then add the exchange to memory so facts can be extracted or updated.

**Q16. What are the risks of long-term memory?**  
Cross-user leakage if `user_id` is wrong or hardcoded, storing sensitive data, stale or wrong memories, and prompt bloat. Mitigate with authenticated user ids, deletion options, review, and relevance-based retrieval.

**Q17. Buffer vs window vs summary memory?**  
Buffer keeps everything (complete but unbounded). Window keeps the last k turns (bounded but forgets). Summary compresses history with extra LLM calls (compact but may lose details).

### Retrieval & async

**Q18. Why expose retrieval as a tool instead of always retrieving?**  
The agent can skip retrieval for greetings or general questions, choose between sources, and re-query with rewritten questions. The tool description tells the model when to use it.

**Q19. Why queue agent or RAG work?**  
To keep the API responsive during slow LLM/retrieval calls, scale workers separately, and track retries and failures. Clients get a job id and poll status.

**Q20. What should a job-status endpoint return?**  
Whether the job exists (404 if not), its status (queued, started, finished, failed), the result when finished, and error details when failed.

### Data & voice agents

**Q21. Why does a pandas DataFrame agent require `allow_dangerous_code=True`?**  
It generates and executes Python code. That is powerful for analysis but risky with untrusted questions; sandbox it, use read-only data, or prefer constrained SQL tools.

**Q22. What are the stages of a voice agent, and what is the main UX challenge?**  
Speech-to-text → LLM/agent with tools → text-to-speech. Latency is the main challenge; stream audio, keep spoken answers short, and handle recognition failures.

### Production session state

**Q23. How do you isolate conversation state per user in web or chat apps?**  
Store state per session/chat/thread: Chainlit `cl.user_session`, Telegram `chat.id`, LangGraph `thread_id`. Never keep one global history shared by all users.

**Q24. How do you manage secrets in agent projects?**  
Load keys and database passwords from environment variables or a secret manager, never commit `.env`, and rotate any credential that was committed.

---

## Part B — Spot the Bug: Agent Debugging Scenarios

For each scenario: identify the symptom, the root cause, and the fix.

**S1. The agent never stops planning.**  
*Symptom:* PLAN steps continue and token usage climbs.  
*Cause:* No step limit in the loop.  
*Fix:* Add `MAX_STEPS`, timeouts, and a fallback message.

**S2. `KeyError` when the model calls a tool.**  
*Symptom:* Crash on `available_tools[name]`.  
*Cause:* The model produced an unknown or misspelled tool name.  
*Fix:* Safe lookup; return an OBSERVE error listing valid tools.

**S3. Tool step loops on the same call.**  
*Symptom:* The same tool is called repeatedly with the same input.  
*Cause:* Tool keeps failing or returns unhelpful output; no repetition detection.  
*Fix:* Detect repeated calls, include the error in the observation, and stop after N repeats.

**S4. The weather tool hangs.**  
*Symptom:* Agent freezes.  
*Cause:* `requests.get` without a timeout.  
*Fix:* Set timeouts and return an error observation.

**S5. A shell command deleted files.**  
*Symptom:* Unexpected system changes after a user prompt.  
*Cause:* `run_command` passes model-generated strings to `os.system`.  
*Fix:* Remove the tool or allowlist safe commands in a sandbox with approval.

**S6. Function arguments parsed with `eval`.**  
*Symptom:* Security review flags code execution risk.  
*Cause:* `eval(response['function_call']['arguments'])`.  
*Fix:* `json.loads` plus schema validation.

**S7. Evaluator always routes to the fallback model.**  
*Symptom:* The first model's answer is never used.  
*Cause:* Router contains `if False:`.  
*Fix:* Compute a real quality check and set `is_good` in state.

**S8. Chatbot forgets earlier turns.**  
*Symptom:* "What is my name?" fails across calls.  
*Cause:* No checkpointer, or a new `thread_id` on every request.  
*Fix:* Compile with a checkpointer and reuse the thread id per conversation.

**S9. Two users see the same conversation.**  
*Symptom:* One user's messages appear for another.  
*Cause:* Shared global history (module-level list or single reference object), or the same `thread_id` for everyone.  
*Fix:* Per-session/per-chat/per-thread state.

**S10. Conversation history is overwritten.**  
*Symptom:* Only the latest message remains in state.  
*Cause:* `messages` field without the `add_messages` reducer.  
*Fix:* `Annotated[list, add_messages]`.

**S11. Queued job result is a coroutine or empty.**  
*Symptom:* `/job-status` returns nothing useful.  
*Cause:* RQ job defined as `async def`; worker doesn't await it.  
*Fix:* Use a synchronous job function or run the coroutine explicitly.

**S12. `/job-status` crashes for a bad id.**  
*Symptom:* 500 error.  
*Cause:* `queue.fetch_job` returns `None`, then `job.return_value()` is called.  
*Fix:* Return 404 for unknown jobs and include job status.

**S13. Memory leaks between users.**  
*Symptom:* The assistant mentions facts from another user.  
*Cause:* Hardcoded `user_id` in memory search/add.  
*Fix:* Use the authenticated user's id for every memory call.

**S14. Credentials in source code.**  
*Symptom:* Secret scanner alerts.  
*Cause:* Database password or API key hardcoded in config.  
*Fix:* Environment variables, rotate exposed credentials, purge from git history.

**S15. DataFrame agent modifies data unexpectedly.**  
*Symptom:* DataFrame values change after questions.  
*Cause:* Generated pandas code runs with write access.  
*Fix:* Pass copies, sandbox execution, restrict to read-only operations.

**S16. Voice agent crashes on silence.**  
*Symptom:* Exception when speech isn't recognised.  
*Cause:* `recognize_google` raises `UnknownValueError`; not handled.  
*Fix:* Catch recognition errors and ask the user to repeat.

**S17. Telegram bot remembers only its last reply.**  
*Symptom:* Bot loses context of what the user said earlier.  
*Cause:* Only the last assistant message is stored and replayed.  
*Fix:* Store full per-chat history with user and assistant roles, trimmed to a budget.

**S18. Streamlit RAG app is slow on every question.**  
*Symptom:* Each question re-embeds documents.  
*Cause:* Streamlit reruns the script and rebuilds the vector store.  
*Fix:* Cache setup with `@st.cache_resource` and persist the index.

🧪 Pick three scenarios, reproduce them in small scripts, and write root cause → fix.


---

## Part C — LangChain & Agentic Questions from the Telusko Course

Grounded in [telusko-aliens/agentic-ai-engineering-with-python](https://github.com/telusko-aliens/agentic-ai-engineering-with-python). Guides: [LangChain Core Building Blocks](../01-foundations-agents/LANGCHAIN-CORE-BUILDING-BLOCKS.md) · [LangChain Tools, `create_agent` & Middleware](../03-react-and-tool-calling/LANGCHAIN-TOOLS-CREATE-AGENT-MIDDLEWARE.md) · [CrewAI Crews & Flows](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md)

**Q25. What does the `@tool` decorator use to build a tool's schema and description?**  
The function name, type hints (argument schema) and docstring (description). Clear docstrings help the model choose the right tool.

**Q26. After `bind_tools`, who executes the tool?**  
Your code (or the agent runtime). The model only returns `tool_calls` with names, arguments and ids.

**Q27. Why can `reply.content` be empty when tools are bound?**  
The model chose to request a tool instead of answering. Check `reply.tool_calls`.

**Q28. What is a `ToolMessage`, and why does it carry a `tool_call_id`?**  
It holds a tool's result. The id links the result to the specific tool request, which matters when several tools are called in parallel.

**Q29. How do you trace what a `create_agent` run did?**  
Inspect `result["messages"]`: human message, AI messages with `tool_calls`, tool messages, and the final AI message. Or stream with `stream_mode="updates"`.

**Q30. Why return a message like "No order found" instead of raising inside a tool?**  
The model can read the message and respond or retry sensibly; an unhandled exception can break the run.

**Q31. What does `response_format` give an agent?**  
A structured final result in `result["structured_response"]`, e.g. `intent`, `action_taken`, `needs_human`, which application code can use directly.

**Q32. What is agent middleware?**  
Hooks around the agent loop (`before_model`, `wrap_model_call`, `after_model`, `wrap_tool_call`, `dynamic_prompt`) for logging, routing, guardrails, retries, summarisation and PII handling without rewriting the agent.

**Q33. How can middleware reduce cost?**  
Route simple questions to a cheaper model and harder ones to a stronger model with `wrap_model_call`; summarise long histories.

**Q34. How can dynamic tool selection improve safety?**  
Offer only relevant tools for each request, so sensitive tools (refunds, cancellations) are not available unless needed. Keyword rules must be tested.

**Q35. What is runtime context in `create_agent`?**  
Per-invocation data (e.g. customer plan) passed with `context=` and declared by `context_schema`; dynamic prompts can use it without putting it in messages.

**Q36. Redact vs mask vs block in PII middleware?**  
Redact replaces the value with a placeholder, mask hides part of it, block stops the request (raising `PIIDetectionError`).

**Q37. Why validate tool arguments with Pydantic `args_schema`?**  
Invalid values (negative amounts, unsupported options) are rejected before the tool runs, and field descriptions guide the model.

**Q38. `JsonOutputParser` vs structured output?**  
`JsonOutputParser` parses JSON text but does not enforce a schema; structured output validates against a Pydantic model or schema.

**Q39. What is the difference between a CrewAI crew and a flow?**  
A crew coordinates agents and tasks with a process. A flow orchestrates steps with events (`@start`, `@listen`, `@router`), state and persistence, and can run crews inside steps.

**Q40. What do `and_` and `or_` do in CrewAI Flows?**  
`and_` waits for all listed steps before continuing; `or_` continues when any listed step finishes.

**Q41. How do CrewAI guardrails work?**  
A guardrail function validates a task's output; if invalid, the task can be retried up to `guardrail_max_retries`.

**Q42. Knowledge sources vs RAG tool in CrewAI?**  
Knowledge sources are ingested and retrieved by CrewAI automatically; a RAG tool wraps your own retrieval so you control indexing and search.

### Spot the Bug — Telusko-based scenarios

**S19. Tool loop counter never increases.**  
*Symptom:* Step numbers stay at 1; a planned step limit never triggers.  
*Cause:* `step += 1` is outside the `while` loop.  
*Fix:* Indent the increment inside the loop, or use `for step in range(...)`.

**S20. Agent ignores tool results.**  
*Symptom:* The model repeats tool calls or answers without the data.  
*Cause:* Tool results were not appended as `ToolMessage`s linked to the call id.  
*Fix:* Append each tool result message before calling the model again.

**S21. Tool receives invalid arguments.**  
*Symptom:* Negative amount or unsupported currency causes wrong output or errors.  
*Cause:* No input validation.  
*Fix:* Add a Pydantic `args_schema` with constraints and allowed values.

**S22. Conversation memory disappears between turns.**  
*Symptom:* Agent forgets the user's name.  
*Cause:* No checkpointer, a new `thread_id` each turn, or `InMemorySaver` lost after restart.  
*Fix:* Use a checkpointer, reuse the thread id, and use persistent storage in production.

**S23. Dynamic model routing never picks the strong model.**  
*Symptom:* Hard questions go to the cheap model.  
*Cause:* The latest message is a tool result, so keyword checks miss the user's question.  
*Fix:* Find the latest `HumanMessage`, as the course middleware does.

**S24. Dynamic tool selection hides a needed tool.**  
*Symptom:* User asks about a refund in unusual words and the agent cannot start it.  
*Cause:* Keyword list does not match the phrasing.  
*Fix:* Broaden rules, use intent classification, or include safe fallback tools.

**S25. PII still reaches the model.**  
*Symptom:* Phone numbers appear in model input.  
*Cause:* Built-in detector does not match the local phone format.  
*Fix:* Add a custom `detector` for that format and test with real examples.

**S26. Summary loses important details.**  
*Symptom:* Agent forgets IDs mentioned early.  
*Cause:* Aggressive summarisation; important facts compressed away.  
*Fix:* Tune `trigger`/`keep`, store key facts in custom state or long-term memory.

**S27. CrewAI flow file has duplicated classes.**  
*Symptom:* Confusing behaviour or errors when editing.  
*Cause:* Imports and classes pasted twice; first copy has a `quanity` typo.  
*Fix:* Keep a single definition and run a linter to catch duplicate definitions and typos.

**S28. HITL flow cannot resume later.**  
*Symptom:* Approval requested via console `input()` blocks the process.  
*Cause:* Demo-style synchronous input without persistence.  
*Fix:* Use persisted flow state or durable checkpoints and asynchronous approval.

---

**Back to:** [Interview Question Bank](INTERVIEW-QUESTIONS.md) · [Must-Do Projects](MUST-DO-PROJECTS.md) · [README](../README.md)

---

## Part D — RAG & Enterprise RAG Questions from the Telusko Course

### Interview Questions (Q43–Q54)

**Q43. Why does pure dense vector search fail on error codes, SKUs, or invoice IDs, and how do you fix it?**  
Dense embeddings compress text into semantic meaning and often treat rare alphanumeric tokens like `ERR-402` as noise. Pair dense search with **BM25 / PostgreSQL `TSVECTOR`** lexical search and combine both ranked lists with **Reciprocal Rank Fusion (RRF)**: $\text{RRF}(d) = \sum_i \frac{1}{k + \text{rank}_i(d)}$ ($k = 60$).

**Q44. Why use Reciprocal Rank Fusion (RRF) instead of adding BM25 scores and cosine similarity directly?**  
Cosine similarity lives in $[-1, 1]$ while BM25 scores are unbounded positive floats that vary by query length and corpus statistics. Raw weighted sums are brittle and need constant recalibration; RRF depends only on **rank positions**, making fusion scale-free and robust.

**Q45. What is the difference between a bi-encoder (embedding model) and a cross-encoder (reranker), and why use both?**  
A bi-encoder embeds query and chunk separately (fast ANN lookup over millions of chunks, but no token-to-token attention between query and chunk). A cross-encoder reads `(query, chunk)` jointly (much sharper relevance scoring, but too slow over the whole corpus). Retrieve broadly with bi-encoder + BM25 ($k = 10\text{–}20$), then rerank down to top $3\text{–}4$ with a cross-encoder (`BAAI/bge-reranker-base`) and a minimum score threshold.

**Q46. Why should you apply a minimum score cutoff after reranking instead of always passing top-$k$ chunks to the LLM?**  
If the knowledge base has no answer, the "top 4" chunks are still irrelevant garbage. Passing them forces or tempts the LLM to hallucinate. Cutting below `MIN_RERANK_SCORE` lets the corrective loop rewrite the query or cleanly abstain/escalate.

**Q47. Why is asking an LLM "Are your citations accurate?" weaker than deterministic quote verification?**  
LLMs frequently rationalize their own paraphrases as grounded. Instead, require structured output with `(chunk_number, verbatim_quote)` and verify `normalise(quote) in normalise(chunk.content)` in Python—zero cost, 100% deterministic, with an automatic one-shot retry if a quote fails.

**Q48. Why must RBAC / ACL filtering happen BEFORE vector search rather than in the LLM prompt or post-retrieval?**  
Post-retrieval filtering leaks forbidden chunks into top-$k$ slots (pushing out allowed chunks), leaves the door open to prompt injection if forbidden text ever enters context, and violates least-privilege auditing. Enforce RBAC in the SQL `WHERE` / CTE clause (or vector DB pre-filter) using the authenticated user record from the DB—never from the user prompt.

**Q49. How should an enterprise RAG system handle document versions (e.g., `travel-policy-v2` vs `travel-policy-v3`)?**  
Store `(title, version, status, content_hash)`. Mark older versions `status = 'superseded'` and exclude them by default (`status = 'active'`). Run a lightweight intent classifier (`wants_history: bool`) so historical questions explicitly opt into superseded rows and attach a visible *"This quotes a superseded version"* warning.

**Q50. When should you separate Retrieval Evaluation from Generation Evaluation?**  
Always. If a RAG answer is wrong, **Recall@k / MRR / NDCG@k** tells you whether the retriever failed to fetch the right chunk (fix chunking, hybrid search, query rewriting, or reranking), whereas **Faithfulness / Groundedness / Citation Verification** tells you whether the LLM ignored or distorted good context (fix prompt, temperature, model, or quote check).

**Q51. Explain Precision@k vs Recall@k vs MRR vs NDCG@k.**  
- **Precision@k:** fraction of retrieved top-$k$ chunks that are relevant (noise control).  
- **Recall@k:** fraction of all relevant chunks found in top-$k$ (coverage).  
- **MRR:** average $1 / \text{rank}$ of the *first* relevant chunk (ideal for single-fact lookup).  
- **NDCG@k:** position-discounted ranking quality supporting graded relevance (rewards putting the best chunks at rank 1 over rank 4).

**Q52. What is Matryoshka dimensionality reduction and when should you use it?**  
Matryoshka-trained embedding models pack core semantic information into earlier vector dimensions, allowing truncation (e.g., $1536 \to 256$) for $6\times$ smaller indexes and faster HNSW search with minimal recall loss—as long as both indexing and querying use the exact same dimension.

**Q53. How do you defend a RAG pipeline against indirect prompt injection hidden inside uploaded documents?**  
Wrap retrieved chunks in explicit data delimiters, instruct the system prompt to treat retrieved text strictly as untrusted data (never instructions), never allow document text to trigger privileged tool calls, enforce RBAC in SQL, and scrub PII/secrets before indexing and audit logging.

**Q54. How can you run a full Telusko-style Enterprise RAG stack using free / open-weight models instead of paid APIs?**  
Use **PostgreSQL + pgvector** in Docker, local **Hugging Face** embeddings (`BAAI/bge-small-en-v1.5`, 384 dims) and local cross-encoder reranker (`BAAI/bge-reranker-base`), plus **Groq** (`llama-3.1-8b-instant` for intent/grading and `llama-3.3-70b-versatile` for grounded structured answers).

---

### Spot-the-Bug RAG Scenarios (S29–S33)

**S29 — Post-Retrieval RBAC Leak:**  
*Bug:* The backend runs `store.similarity_search(question, k=4)` globally and then adds `"Do not reveal HR policies if the user is not in HR"` to the system prompt.  
*Why it breaks:* (1) Prompt injection can extract the HR chunks already sitting in context; (2) forbidden chunks consume top-4 slots and crowd out allowed chunks.  
*Fix:* Enforce `visibility` and `department` predicates in SQL (`WITH readable AS (...)`) or vector-store pre-filters using the server-side authenticated `User` record.

**S30 — Embedding Model / Dimension Mismatch:**  
*Bug:* Documents were indexed with `BAAI/bge-small-en-v1.5` (384 dims), while the query service switched to `text-embedding-3-small` (1536 dims) or `dimensions=256`.  
*Why it breaks:* Vector spaces from different models are completely incompatible (and mismatched dimensions throw DB errors).  
*Fix:* Version the embedding model name and dimension in config/table metadata; re-index when changing embedding models.

**S31 — Unbounded Corrective RAG Loop:**  
*Bug:* `while not grade.sufficient: query = rewrite(query); hits = search(query)` with no attempt counter.  
*Why it breaks:* For out-of-domain questions, the loop runs forever, burning tokens and hanging the API request.  
*Fix:* Enforce `MAX_ATTEMPTS = 2` (or `3`), then abstain cleanly and escalate to a human ticket.

**S32 — Stale Keyword Index Drift:**  
*Bug:* Chunks are updated in Postgres, but the separate BM25 pickle file on disk is only rebuilt manually once a month.  
*Why it breaks:* Hybrid search returns deleted or outdated chunks from BM25 that disagree with current vector chunks.  
*Fix:* Use Postgres `search_text TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', content)) STORED` with a GIN index so lexical and vector indexes update atomically in one transaction.

**S33 — Unverified LLM Citations:**  
*Bug:* The prompt says *"Include citations like [1]"* and trusts whatever the model outputs.  
*Why it breaks:* Models often fabricate plausible-sounding quotes or point `[1]` at a chunk that doesn't contain the claim.  
*Fix:* Require structured `Citation(chunk_number, quote)`, verify `normalise(quote) in normalise(chunk.content)` in Python, retry once on failure, and flag ungrounded answers.
