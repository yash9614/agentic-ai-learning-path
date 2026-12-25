# Agentic AI Diagrams & Decision Matrices

Visual mental models and quick decision tables for designing agents, based on the reference projects in [Nrish_Karik_SataDience](https://github.com/yash9614/Nrish_Karik_SataDience) (`full-stack-ai-with-python`, `generative-ai-mastery/Materials`) and this repo's stages.

## Diagrams

### 1. Agent loop with tools and limits

```mermaid
flowchart TD
    U[User request] --> M[Model decides next step]
    M -->|tool call| T[Execute tool<br/>validate args, timeout]
    T --> O[Observation added to state]
    O --> M
    M -->|final answer| F[Respond]
    M -. step limit / repeated calls .-> X[Stop safely]
    T -. sensitive action .-> H[Human approval]
    H --> T
```

### 2. LangGraph agent with checkpointing and memory

```mermaid
flowchart LR
    IN[Input + thread_id] --> A[Agent node<br/>model with tools]
    A -->|tool calls| TN[Tool node]
    TN --> A
    A -->|done| OUT[Response]
    CP[(Checkpointer<br/>per thread_id)] <--> A
    LT[(Long-term memory<br/>per user_id)] -->|relevant facts| A
    A -->|new facts| LT
```

### 3. Routing / evaluator workflow

```mermaid
flowchart TD
    S((START)) --> C[Classifier or first model]
    C --> R{Conditional edge}
    R -->|route A| A[Specialist A]
    R -->|route B| B[Specialist B]
    R -->|good answer| E[End]
    A --> E
    B --> E
```

### 4. Queued agent / RAG request

```mermaid
sequenceDiagram
    participant C as Client
    participant API as FastAPI
    participant Q as Queue
    participant W as Worker (agent / RAG)
    C->>API: submit request
    API->>Q: enqueue job
    API-->>C: job_id
    W->>Q: take job and run
    W->>Q: store result or failure
    C->>API: poll job status
    API-->>C: status + result
```

### 5. Voice agent

```mermaid
flowchart LR
    MIC[Microphone] --> STT[Speech-to-Text]
    STT --> AG[Agent + tools + memory]
    AG --> TTS[Text-to-Speech]
    TTS --> SPK[Speaker]
```

### 6. Multi-source knowledge agent

```mermaid
flowchart TD
    Q[Question] --> R{Agent chooses source}
    R --> V[Vector / hybrid retrieval]
    R --> D[DataFrame / SQL tool]
    R --> W[Web search]
    V --> G{Relevant?}
    G -->|no, retries left| RW[Rewrite query] --> V
    G -->|yes| A[Answer with citations]
    D --> A
    W --> A
```

## Decision matrices

### 1. Workflow vs agent vs multi-agent

| Option | Use when | Watch out for |
|--------|----------|---------------|
| Fixed chain / workflow | Steps are known in advance | Less flexible |
| Single tool-calling agent | Steps depend on intermediate results | Loops, tool misuse; add limits |
| LangGraph workflow with agent nodes | Mix of fixed paths and decisions | More design work |
| Multi-agent (supervisor / handoffs) | Distinct specialities, separate tools or context | Cost, coordination, debugging |

### 2. Prompted loop vs native tool calling vs LangGraph

| Approach | Reliability of tool requests | State & memory | Best for |
|----------|------------------------------|----------------|----------|
| Prompted JSON loop | Depends on prompt + structured output | Manual history list | Learning mechanics, custom formats |
| Native tool calling | High (schema-based) | Manual | Simple agents |
| LangGraph | High | Built-in state, checkpointers, stores | Production agents, HITL, streaming |

### 3. Memory layer selection

| Need | Choice |
|------|--------|
| Remember current conversation | Checkpointer + `thread_id` |
| Bound cost of long chats | Window memory or token trimming |
| Very long chats with key facts | Summary memory |
| Remember user facts across conversations | Long-term store / mem0 + `user_id` |
| Relationships between entities | Graph memory (e.g. Neo4j) |

### 4. Sync vs async vs queued execution

| Pattern | Use when | Notes |
|---------|----------|-------|
| Synchronous request | Fast answers (seconds) | Simple; can time out on long tasks |
| Async handlers | Many concurrent I/O-bound calls | Don't block the event loop with sync calls |
| Streaming | Chat UIs needing tokens or step updates | LangGraph stream modes |
| Queue + workers | Long jobs, bursts, retries | Return job id; poll status; handle failures |

### 5. Knowledge source for an agent

| Question type | Source |
|---------------|--------|
| About private documents | Retrieval tool over vector/hybrid index |
| Counts, aggregates, comparisons on tables | SQL tool (read-only) or sandboxed DataFrame agent |
| Latest information | Web search tool |
| Relationships / multi-hop | Graph database |
| Simple general knowledge | No tool; answer directly |

### 6. Tool safety checklist

- [ ] Least privilege: tools can do only what the task needs.
- [ ] No arbitrary shell or code execution; if unavoidable, sandbox + allowlist + approval.
- [ ] Validate tool arguments with schemas; parse JSON with `json.loads`, never `eval`.
- [ ] Timeouts and error observations for every external call.
- [ ] Step limits and repeated-call detection.
- [ ] Human approval for irreversible actions (payments, deletes, sending messages).
- [ ] Treat retrieved documents and tool outputs as untrusted (prompt injection).
- [ ] Per-user isolation of memory and state.
- [ ] Secrets only from environment variables.
- [ ] Log decisions, tool calls and results for debugging.

---

**Back to:** [Debugging & Interview Questions](DEBUGGING-SCENARIOS.md) · [Must-Do Projects](MUST-DO-PROJECTS.md) · [README](../README.md)

## From the Telusko Course: LangChain, Middleware & CrewAI

### 7. LangChain agent stack

```mermaid
flowchart TD
    U[User message] --> MW[Middleware<br/>PII, prompt, routing]
    MW --> A[create_agent loop]
    A --> M[Chat model bound to tools]
    M -->|tool_calls| T[Validated tools<br/>args_schema]
    T -->|ToolMessage| A
    M -->|final| SO[Structured response<br/>response_format]
    CP[(Checkpointer<br/>thread_id)] <--> A
```

### 8. CrewAI flow driving crews

```mermaid
flowchart LR
    S[start: receive topic] --> RC[Research crew]
    RC --> WC[Writing crew]
    WC --> SV[Save article]
    ST[(Flow state<br/>topic, research, article)] <--> RC
    ST <--> WC
    P[(Persisted state<br/>@persist)] <--> ST
```

### 7b. Chain vs agent vs crew vs flow

| Option | Control flow | Best for |
|--------|--------------|----------|
| LCEL chain | Fixed pipeline (`prompt \| model \| parser`) | Predictable transformations |
| `create_agent` | Model-driven tool loop | Tool-using assistants |
| LangGraph | Explicit state graph | Custom loops, HITL, complex state |
| CrewAI crew | Role-based agents and tasks | Multi-agent collaboration |
| CrewAI Flow | Event-driven steps with state | Orchestrating crews and business processes |

### 8b. Middleware selection

| Problem | Middleware |
|---------|-----------|
| Long conversations exceed context/cost | `SummarizationMiddleware` |
| Flaky external tools | `ToolRetryMiddleware` |
| Personal data in messages | `PIIMiddleware` (redact/mask/block) |
| Cost: simple vs hard questions | Dynamic model routing with `wrap_model_call` |
| Too many or sensitive tools | Dynamic tool selection |
| Per-customer behaviour | `dynamic_prompt` + runtime context |
| Track actions (tool count, refund started) | Custom `AgentMiddleware` with custom state |

---

**Back to:** [Debugging & Interview Questions](DEBUGGING-SCENARIOS.md) · [Must-Do Projects](MUST-DO-PROJECTS.md) · [README](../README.md)

---

## RAG & Open-Weight Stack Decision Matrices (from Telusko RAG Modules)

### Chunking Strategy Selector

| Document Type | Recommended Strategy | Typical Settings |
|---------------|----------------------|------------------|
| Structured Markdown / Policies / Runbooks | `MarkdownHeaderTextSplitter` + secondary `RecursiveCharacterTextSplitter` | Keep headers in metadata; 300–600 chars, 15% overlap |
| General Prose / PDFs | `RecursiveCharacterTextSplitter` | `chunk_size=400–800`, `chunk_overlap=60–100` |
| Dense Technical Docs / Legal Clauses | Parent-Child (Small-to-Big) or Contextual Retrieval | Embed 200-char child, return 1000-char parent |

### Retrieval & Reranking Selector

| Workload Characteristic | Recommended Retrieval Stack |
|-------------------------|-----------------------------|
| Pure semantic FAQ / conceptual docs | Dense embeddings + MMR (`fetch_k=20, k=4`) |
| Error codes, SKUs, API names, policies | **Hybrid (BM25/TSVECTOR + Dense + RRF $k=60$)** + Cross-Encoder Rerank |
| Enterprise multi-department / versioned policies | **Postgres + pgvector** (pre-retrieval SQL RBAC + HNSW + GIN + RRF + Rerank + Citation Verification + Audit Log) |
| Multi-hop or uncertain KB coverage | **Adaptive + Corrective RAG** (router $\to$ hybrid+rerank $\to$ grader $\to$ bounded rewrite $\to$ abstain) |

### Open-Weight Free-Tier RAG Stack (Groq + Hugging Face)

| Layer | Paid Default in Course | Open-Weight / Free Drop-in |
|-------|------------------------|----------------------------|
| Embeddings | `OpenAIEmbeddings("text-embedding-3-small")` | `HuggingFaceEmbeddings("BAAI/bge-small-en-v1.5")` (EN) or `intfloat/multilingual-e5-small` (multilingual) |
| Reranker | `ChatOpenAI("gpt-4o-mini")` structured ratings | Local `CrossEncoder("BAAI/bge-reranker-base")` or `ms-marco-MiniLM-L-6-v2` |
| Fast Router / Grader / Intent | `ChatOpenAI("gpt-4o-mini")` | `ChatGroq(model="llama-3.1-8b-instant", temperature=0)` |
| Grounded Answer / Supervisor | `ChatOpenAI("gpt-4o-mini" / "gpt-4o")` | `ChatGroq(model="llama-3.3-70b-versatile", temperature=0)` |
| Vector + FTS + RBAC Store | Chroma (local) / Postgres + pgvector (prod) | Same! Both are free & open source |

## From the Sourangshu Pal LangChain Tutorials

### Human-in-the-loop approval with `HumanInTheLoopMiddleware`

```mermaid
sequenceDiagram
    participant U as User / Reviewer
    participant A as create_agent
    participant C as Checkpointer
    participant T as Gated tool
    U->>A: invoke(question, thread_id)
    A->>A: Model proposes gated tool call
    A->>C: Save paused state for thread_id
    A-->>U: interrupts (approve / edit / reject)
    U->>A: Command(resume=decision), same thread_id
    A->>C: Load paused state
    alt approved or edited
        A->>T: Execute tool
        T-->>A: Result
    else rejected
        A->>A: Skip tool, explain
    end
    A-->>U: Final answer
```

### Choosing a retriever source

| Need | Retriever | Watch out for |
|------|-----------|---------------|
| Private documents you indexed | Vector store retriever (FAISS, Chroma, pgvector) | Stale index, metadata filtering |
| Academic papers | `ArxivRetriever` | Latency, abstracts only |
| General knowledge / definitions | `WikipediaRetriever` | Outdated pages, language |
| Current events / live web | `TavilySearchAPIRetriever` | API key, cost, untrusted content |
| Private + general knowledge | Vector retriever + external retrievers via `RunnableParallel` | Duplicates, conflicting sources |

### Choosing an agent harness

| Need | Choice |
|------|--------|
| Learning how agents reason | Legacy prompt-based ReAct (study only) |
| Most tool-using assistants | `create_agent` + middleware |
| Approval, retries, summarization, limits | `create_agent` + middleware |
| Long, open-ended, multi-step work | `create_deep_agent` |
| Custom control flow, branching graphs | LangGraph directly |
| Role-based collaboration | CrewAI crews/flows or supervisor pattern |

---

## Advanced RAG Paradigm & LLM Gateway Matrices (from Bootcamp Dumps)

### Retrieval Paradigm Selector (Traditional vs Vectorless vs CAG vs GraphRAG vs Multimodal)

| Paradigm | Core Mechanism | Best Fit | Watch-Out |
|----------|----------------|----------|-----------|
| **Traditional Hybrid RAG** | BM25/TSVECTOR + Dense Embeddings + RRF + Rerank | Large heterogeneous KBs (10k–10M+ chunks), policies, support | Chunking can split tables & cross-references |
| **Vectorless RAG (PageIndex)** | Hierarchical ToC Tree + LLM reasoning tree search | 1–50 deep structured docs (10-K filings, legal contracts, manuals) | +1 LLM reasoning call per query; pair with vector doc-filter at scale |
| **CAG (KV/Prompt Cache + Semantic Cache)** | Preload bounded corpus or cache prior `(q, a)` vectors | Stable bounded docs (< 50k tokens) or high-repeat FAQ traffic | Scope semantic caches by `(tenant_id, role, doc_version)` + TTL |
| **GraphRAG (Neo4j + Cypher)** | Entity-relation graph traversal + vector hybrid | Multi-hop entity joins, org/supply-chain/regulatory lineage | Enforce read-only DB role + `validate_cypher=True` + Few-Shot prompts |
| **Multimodal RAG** | PyMuPDF + CLIP or VLM Multi-Vector Summaries | PDFs with charts, diagrams, screenshots, and financial tables | Use Multi-Vector summaries (not CLIP alone) for dense numeric tables |

### Guardrails & LLM Gateway Layer Matrix

| Concern | Recommended Production Pattern |
|---------|--------------------------------|
| PII & API-key leaks | Deterministic `PIIMiddleware` / regex scrubber (< 1 ms) before LLM & audit logs |
| Prompt injection & policy violations | Layered: deterministic blocklist + lightweight judge LLM + HITL on destructive tools |
| Provider rate limits / outages | LiteLLM Gateway fallback chain (`groq/llama-3.3-70b -> groq/llama-3.1-8b -> ollama/llama3.2`) |
| Latency & cost optimization | Complexity router (`classify_task`) + scoped semantic cache + LangSmith tracing |

---

## Bootcamp Round 3 Matrices

### Evaluation Metric Selector

| Question you need answered | Metric / evaluator | Reference needed? |
|----------------------------|--------------------|-------------------|
| Is the answer factually right? | Correctness (LLM judge vs ground truth) | Yes |
| Does the answer address the question? | Relevance / answer relevancy | No |
| Is the answer supported by context? | Groundedness / faithfulness | No |
| Did retrieval fetch relevant chunks? | Retrieval relevance + Recall@k / MRR | Labels for Recall@k |
| Is the answer too long? | Concision heuristic | Yes (length of reference) |

### Vector Store vs Vector Database (Bootcamp Rule of Thumb)

| | Vector store | Vector database |
|-|--------------|-----------------|
| Scale | < 1M vectors | Billions |
| Features | Basic similarity search | Filters, metadata queries, CRUD |
| Deployment | Local / in-memory | Distributed / cloud |
| Use when | Prototyping, research, limited budget | Production, HA, multi-tenant |

### Agent Harness Building Blocks

| Need | Building block |
|------|----------------|
| Always-on project conventions | `CLAUDE.md`-style memory file |
| Reusable procedure loaded on demand | Skill |
| Specialised task with isolated context | Subagent |
| Deterministic automation on events | Hook |
| Share the above across projects | Plugin |

## Bootcamp Round 4 Matrices

### Query Transform Selector

| Query symptom | Transform | Extra LLM calls |
|---------------|-----------|-----------------|
| Short or vague query, on-topic documents exist | Query expansion | 1 |
| Multi-part or comparison question | Query decomposition (independent) | 1 + 1 per sub-question |
| Multi-hop question with dependent steps | Sequential decomposition | 1 per step |
| Question wording differs from document wording | HyDE | 1 |
| Clear question, good retrieval | None | 0 |

### Retrieval Strategy Selector

| Situation | Strategy |
|-----------|----------|
| Mix of paraphrases and exact terms / codes | Hybrid `EnsembleRetriever` (tune `weights`) |
| Top-k full of near-duplicates | MMR (`lambda_mult` < 1) |
| Need precise final top-k | Rerank: local cross-encoder, or LLM listwise / pointwise |
| Retrieved docs sometimes off-topic, web allowed | Corrective RAG (grade → rewrite → web search) |
| Mix of chit-chat, in-domain and fresh questions | Adaptive RAG (router + self-correction) |
| Several indexes / agent decides retrieval | Agentic RAG with retriever tools |

### Memory & State Schema Selector

| Need | Choice |
|------|--------|
| Memory for an LCEL chain | `RunnableWithMessageHistory` + `session_id` |
| Memory for a LangGraph chatbot / RAG agent, HITL, time travel | Checkpointer (`MemorySaver`, SQLite, Postgres) + `thread_id` |
| Long conversations exceeding context | `trim_messages` or summarization; long-term facts in a store |
| Simple internal state | `TypedDict` |
| Attribute-style access | `dataclass` |
| Runtime validation of external input | Pydantic `BaseModel` |

## Industry Matrices: MCP Primitives, MCP vs A2A, A2A Security & Approval Design

### MCP Primitive Selector

| Need | Primitive | Controlled by |
|------|-----------|---------------|
| Model decides to act or look something up | Tool | Model |
| Host attaches read-only context | Resource | Application |
| Host reads one item by ID | Resource template | Application |
| User picks a reusable workflow template | Prompt | User |
| Client must learn that data changed | Resource subscription + `notifications/resources/updated` | Server pushes, client re-reads |

### MCP vs A2A Selector

| Situation | Choice |
|-----------|--------|
| Connect an agent to tools, databases, files | MCP |
| Delegate an outcome to another autonomous agent | A2A |
| Specialist agent uses tools internally and is called by other agents | A2A at the boundary, MCP inside |
| Need change notifications for data | MCP resource subscriptions |
| Need long-running task states and artifacts | A2A tasks |

### A2A Security Outcome Matrix

| Condition | Where it is decided | Result |
|-----------|--------------------|--------|
| Request for the Agent Card | Public path | Card returned without credentials |
| No API key | Authentication middleware | HTTP 401 `missing API key` |
| Unknown API key | Authentication middleware | HTTP 401 `invalid API key` |
| Valid key, missing skill scope | Executor | Task `REJECTED` |
| Valid key with required scope | Executor | `WORKING` → artifact → `COMPLETED` |

### Agent Action Approval Selector

| Action | Control |
|--------|---------|
| Read-only lookup | Tool allowed, scoped to the user |
| Reversible low-risk write | Deterministic validation + audit log |
| Policy decision (refund eligibility) | Deterministic rules; LLM only recommends |
| Money movement or irreversible action | Asynchronous human approval, row locks, re-validation, idempotent execution |
| LLM recommendation disagrees with verified data | `MANUAL_REVIEW` |

## Observability & MCP/A2A Debugging Matrices (Telusko Parts 33 & 34 Notes)

Guides: [LLM Observability: Tracing, Monitoring, Cost and Latency](../06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md) · [MCP & A2A Integration Debugging](../07-mcp-integration/MCP-A2A-INTEGRATION-DEBUGGING-AND-CLIENT-PITFALLS.md)

### Tracing vs Monitoring vs Evaluation

| Question | Use | Output |
|----------|-----|--------|
| Why did this one request fail or answer badly? | Tracing | Run tree with inputs, outputs, timings, tokens, errors |
| Is the system healthy across all users? | Monitoring | Trace/error counts, P50/P99 latency, cost, tokens, latency by tool |
| Is the output good, and did a change improve it? | Evaluation | Scores on a dataset (LLM-as-judge, heuristics, references) |
| Who should hear about a regression? | Alerts | Notifications on cost, errors, P99 latency, feedback score |

### Latency Signal Selector

| Signal | Describes | Use when |
|--------|-----------|----------|
| Average | Mean, pulled by outliers in either direction | Rough capacity estimates only |
| P50 | Typical request | User experience for most traffic |
| P95 / P99 | Tail / bad experience | SLOs, alerting, finding retry loops and slow tools |
| Latency by tool | Median per tool | Deciding which tool to optimize or cache |

### Observability Backend Selector

| Constraint | Choice |
|------------|--------|
| LangChain / LangGraph app, zero code changes | LangSmith via `LANGSMITH_*` environment variables |
| Data must stay in your infrastructure | Self-hosted Langfuse or Arize Phoenix |
| Multiple backends or non-Python services | OpenTelemetry instrumentation |
| Cost across many model providers | LLM gateway logging (LiteLLM) plus tracing |

### MCP / A2A Symptom → First Check

| Symptom | First check |
|---------|-------------|
| Import errors in a new MCP project | Project not named after a dependency (`mcp`) |
| Cannot list prompts or templates | Use a client session (`list_prompts`, `list_resource_templates`) |
| Subscribed but silent | URI spelling on both sides, `message_handler`, notify step called |
| A2A client cannot find agent | Open `/.well-known/agent-card.json` |
| No artifact in A2A stream | Executor calls `add_artifact` before `complete()`; check terminal state |
| Orchestrator answers from memory | Grounding instruction in the system prompt; confirm remote calls in traces |
| 401 vs `REJECTED` | 401 = authentication (middleware); `REJECTED` = authorization (executor) |

## Review-Gap Matrices: Agent Frameworks, Checkpointers & Evaluation

### Agent Framework Selector

| Need | Good fit | Why |
|------|----------|-----|
| Explicit state machine, cycles, durable HITL, time travel | LangGraph | Graph state, checkpointers, `interrupt()`, streaming |
| Role-based collaboration with tasks and crews, quick multi-agent prototypes | CrewAI | Agents/tasks/crews, hierarchical manager, Flows for control |
| Lightweight agents with handoffs, guardrails and sessions, OpenAI-compatible models | OpenAI Agents SDK | Small core (Agent, Runner, tools, handoffs), tracing; runs open-weight models via compatible endpoints |
| Conversational multi-agent patterns and research-style collaboration | AutoGen / AG2 | Message-driven multi-agent conversations |
| Cross-framework or cross-vendor agent communication | A2A (any framework inside) | Protocol boundary; frameworks stay internal |

### Checkpointer Selector

| Situation | Checkpointer |
|-----------|--------------|
| Unit tests, notebooks | `InMemorySaver` |
| Local development, single process | `SqliteSaver` |
| Production, multiple workers, HITL that survives deploys | `PostgresSaver` / `AsyncPostgresSaver` |

### LangGraph Control-Flow Selector

| Need | Construct |
|------|-----------|
| Fixed parallel branches | Multiple edges + reducer on shared keys |
| Dynamic number of parallel workers | `Send` from a conditional edge + reducer |
| Update state and route in one node | `Command(update=..., goto=...)` |
| Pause for a human | `interrupt()` + `Command(resume=...)` + checkpointer |
| Reuse a graph inside another | Subgraph as a node, or wrapped invoke |

### Evaluation Tool Selector

| Question | Tool |
|----------|------|
| What happened in this run? | LangSmith / Langfuse tracing |
| How good is retrieval and grounding on a golden set? | RAGAS (context precision/recall, faithfulness, relevancy) |
| Did a change improve results across versions? | LangSmith datasets + experiments, with RAGAS or custom evaluators |
| Are tool calls and goals correct for agents? | RAGAS agent metrics, trajectory checks, task-specific tests |


---

## Course Code Diagrams: MCP, A2A Security & LangSmith (Sessions 33–34)

### MCP primitives

```mermaid
flowchart LR
    U["User picks a prompt"] --> P["Prompts<br/>explain_topic, quiz_me"]
    A["Application loads context"] --> R["Resources<br/>notes://all, tasks://all"]
    A --> T["Resource template<br/>notes://{index}"]
    M["Model chooses an action"] --> TL["Tools<br/>add, add_note, add_task"]
    TL -->|resource changed| S["Subscriptions"]
    S -->|notifications/resources/updated| A
```

### Subscription sequence

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Notes Server
    C->>S: resources/subscribe notes://all
    S-->>C: ok
    C->>S: tools/call add_note
    S-->>C: notifications/resources/updated notes://all
    C->>S: resources/read notes://all
    S-->>C: updated notes
    C->>S: resources/unsubscribe notes://all
```

### A2A discovery and task states

```mermaid
stateDiagram-v2
    [*] --> Discovered: read public Agent Card
    Discovered --> SUBMITTED: SendMessage
    SUBMITTED --> WORKING
    WORKING --> COMPLETED: artifact returned
    WORKING --> REJECTED: missing scope / skill
    WORKING --> FAILED: exception
    WORKING --> INPUT_REQUIRED: needs more input
    WORKING --> AUTH_REQUIRED: needs more credentials
    WORKING --> CANCELED: canceled
```

### Auth flow: 401 in middleware vs REJECTED in executor

```mermaid
flowchart TD
    REQ["Request"] --> KEY{"Valid X-API-Key?"}
    KEY -->|no| E401["HTTP 401<br/>(middleware: authentication)"]
    KEY -->|yes| SK{"skillId known and<br/>scope granted?"}
    SK -->|no| REJ["Task REJECTED<br/>(executor: authorization)"]
    SK -->|yes| OK["WORKING -> COMPLETED"]
```

### LangSmith trace / run tree

```mermaid
flowchart TD
    P["Project: synthetic-support-rag"] --> T["Trace: one question"]
    T --> R1["Run: rag_pipeline"]
    R1 --> R2["Run: keyword_retriever (retriever)"]
    R1 --> R3["Run: generate_answer (llm)"]
```

### MCP vs A2A decision matrix (with trade-offs)

| Question | MCP | A2A |
|---|---|---|
| Other side | Tool / data / prompt | Autonomous agent with its own model |
| Extra LLM hop | No | Yes, inside the remote agent |
| Debugging | Tool inputs/outputs visible | Remote reasoning opaque without shared tracing |
| Use when | Adding capabilities to your agent | Delegating to agents owned by other teams/vendors |

---

## CrewAI Support-Triage Flow: Router, Persist Checkpoint & Human Feedback

From [`examples/crewai-support-triage/support_flow.py`](../examples/crewai-support-triage/support_flow.py); explained in [CrewAI guide, section 13](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md#13-flows-in-depth-persist-resume-vs-fork-conversational-flows-usage).

```mermaid
flowchart TD
    A["receive_ticket<br/>@start"] --> B["classify<br/>runs triage crew"]
    B --> R{"route<br/>@router"}
    R -->|"auto_reply"| S["send_reply"]
    R -->|"refund"| H["review_refund<br/>@human_feedback"]
    H -->|"approved"| AP["refund_approved"]
    H -->|"rejected"| RJ["close_rejected"]
    A -.-> P[("SQLite<br/>@persist checkpoint")]
    B -.-> P
    H -.-> P
    S -.-> P
    AP -.-> P
    RJ -.-> P
```

---

## JPMorgan Applied AI/ML Interview Set: Selected Diagrams

From [JPMORGAN-APPLIED-AI-ML-INTERVIEW.md](JPMORGAN-APPLIED-AI-ML-INTERVIEW.md).

### RAG pipeline with hybrid retrieval and reranking (R1-Q6)

```mermaid
flowchart LR
    subgraph OFF["Indexing (offline)"]
        D["Documents:<br/>policies, regulations"] --> C["Chunk + metadata<br/>(source, date, access tags)"]
        C --> E["Embed chunks"]
        E --> V[("Vector index")]
        C --> K[("Keyword index<br/>BM25")]
    end
    subgraph ON["Answering (online)"]
        Q["User question"] --> ACL["Access filter<br/>(user permissions)"]
        ACL --> RW["Query rewrite /<br/>multi-query"]
        RW --> V
        RW --> K
        V --> F["Hybrid fusion<br/>(e.g. RRF)"]
        K --> F
        F --> RR["Cross-encoder<br/>reranker"]
        RR --> P["Prompt: question +<br/>top chunks"]
        P --> LLM["LLM (open-weight,<br/>e.g. on Groq)"]
        LLM --> A["Answer + citations"]
        A --> CK["Citation / grounding check"]
    end
```

### Production agentic AI for financial services (R2-Q1)

```mermaid
flowchart TB
    U["Customer / analyst"] --> GW["API gateway:<br/>authN, rate limits"]
    GW --> PII["PII detection +<br/>redaction / tokenisation"]
    PII --> IG["Input guardrails:<br/>injection, policy, scope"]
    IG --> ORCH["Agent orchestrator<br/>(LangGraph state machine)"]
    ORCH --> MEM[("Session state +<br/>long-term memory")]
    ORCH --> RET["Permission-filtered<br/>hybrid retrieval + rerank"]
    RET --> KB[("Policies, product docs,<br/>regulations")]
    ORCH --> MCP["MCP tool servers"]
    MCP --> CORE[("Core banking, CRM,<br/>case management")]
    ORCH --> LLM["Model gateway:<br/>routing, fallback, quotas"]
    LLM --> M1["Open-weight LLM<br/>(Groq / self-hosted HF)"]
    ORCH --> RISK{"High-risk action?<br/>(refund, account change,
SAR draft)"}
    RISK -->|"yes"| HITL["Human approval queue"]
    RISK -->|"no"| OG["Output guardrails:<br/>grounding, PII leak, tone"]
    HITL -->|"approved"| OG
    HITL -->|"rejected"| ESC["Escalate / explain"]
    OG --> U
    ORCH -.-> OBS[("Traces, audit log,<br/>eval + drift dashboards")]
    HITL -.-> OBS
    OG -.-> OBS
```

### MCP vs A2A sequence (R2-Q4)

```mermaid
sequenceDiagram
    participant H as Host app + LLM (MCP client)
    participant S as MCP server (accounts tool)
    participant C as Agent A (A2A client)
    participant R as Agent B (A2A server)
    H->>S: initialize / capability negotiation
    S-->>H: supported capabilities
    H->>S: tools/list
    S-->>H: tool names, descriptions, input schemas
    H->>S: tools/call get_transactions(account)
    S-->>H: tool result (data)
    Note over H: host's model reasons over the result
    C->>R: GET /.well-known/agent-card.json
    R-->>C: Agent Card (skills, URL, auth)
    C->>R: SendMessage (task)
    R-->>C: Task SUBMITTED -> WORKING
    Note over R: remote agent runs its own model + tools
    R-->>C: artifact + COMPLETED
```

### Guardrail and evaluation layers for agents (R2-Q5)

```mermaid
flowchart TB
    subgraph RUN["Runtime guardrails"]
        I["User input"] --> G1["Input guardrails:<br/>injection detection, PII masking,<br/>scope / topic policy"]
        G1 --> AG["Agent reasoning"]
        AG --> G2["Tool guardrails:<br/>allow-list, schema validation,<br/>permissions, rate limits"]
        G2 --> TL["Tools / retrieval"]
        TL --> AG
        AG --> G3{"High-risk action?"}
        G3 -->|"yes"| HR["Human approval"]
        G3 -->|"no"| G4["Output guardrails:<br/>grounding / citations, PII leak,<br/>format, toxicity"]
        HR --> G4
        G4 --> O["Response"]
    end
    subgraph EVAL["Evaluation layers"]
        E1["Component: retrieval<br/>recall@k, MRR"]
        E2["Answer: faithfulness,<br/>relevance, correctness"]
        E3["Trajectory: tool choice,<br/>arguments, steps"]
        E4["Safety: red-team,<br/>injection, leakage"]
        E5["Online: traces, feedback,<br/>escalations, drift"]
    end
    RUN -.->|"traces + logs"| E5
    E1 --> GATE{"Release gate<br/>in CI"}
    E2 --> GATE
    E3 --> GATE
    E4 --> GATE
```

### MLOps deploy and monitor loop (R2-Q7)

```mermaid
flowchart LR
    DC["Data + code +<br/>config versions"] --> TR["Training pipeline<br/>(reproducible)"]
    TR --> EV["Validation:<br/>metrics, bias, robustness"]
    EV --> REG[("Model registry<br/>+ approval")]
    REG --> SH["Shadow / canary<br/>deployment"]
    SH --> PR["Production serving<br/>(batch or online)"]
    PR --> MON["Monitoring:<br/>latency, errors, data drift,<br/>prediction drift, quality"]
    MON --> DEC{"Drift or quality<br/>drop?"}
    DEC -->|"no"| PR
    DEC -->|"yes"| RT["Alert, investigate,<br/>retrain or roll back"]
    RT --> TR
```

---

## Wipro AI/ML Interview Set: Selected Diagrams

From [WIPRO-AI-ML-INTERVIEW.md](WIPRO-AI-ML-INTERVIEW.md).

### Chunking strategy decision flow (Wipro Q10)

```mermaid
flowchart TD
    D["Document"] --> T{"What kind of<br/>document?"}
    T -->|"Plain text,<br/>uniform"| F["Fixed-size or<br/>recursive splitting"]
    T -->|"Markdown, HTML,<br/>code, manuals"| S["Structure-aware:<br/>split on headings,<br/>sections, functions"]
    T -->|"Long prose with<br/>topic shifts"| SEM["Semantic chunking:<br/>split where embedding<br/>similarity drops"]
    T -->|"Needs precise match<br/>+ broad context"| PC["Parent-child:<br/>search small chunks,<br/>return parent section"]
    T -->|"Chunks lose context<br/>(pronouns, references)"| LC["Late chunking or<br/>contextual chunk headers"]
    F --> E["Evaluate retrieval on<br/>a question set"]
    S --> E
    SEM --> E
    PC --> E
    LC --> E
```

### Bi-encoder retrieval then cross-encoder reranking (Wipro Q12)

```mermaid
flowchart LR
    Q["Query"] --> BE["Bi-encoder:<br/>embed query"]
    BE --> VS[("Vector / hybrid
search")]
    D["Chunks embedded<br/>offline"] --> VS
    VS -->|"top 30–50 candidates"| CE["Cross-encoder reranker:<br/>score (query, chunk) pairs jointly"]
    Q --> CE
    CE -->|"top 3–5 reordered"| P["Prompt context"]
    P --> LLM["LLM answer<br/>with citations"]
```

### POC-to-production pipeline (Wipro Q21)

```mermaid
flowchart LR
    POC["POC:<br/>works on demo cases"] --> REQ["Production requirements:<br/>SLAs, security, cost,
acceptance metrics"]
    REQ --> DATA["Data hardening:<br/>pipelines, freshness,
access control, PII"]
    DATA --> SAFE["Guardrails + HITL<br/>for high-impact outputs"]
    SAFE --> EVAL["Eval sets + regression
gates in CI"]
    EVAL --> CICD["CI/CD: version prompts,<br/>indexes, models;
staged rollout"]
    CICD --> OBS["Observability:<br/>traces, quality, latency,
tokens, cost"]
    OBS --> PILOT["Pilot with real users"]
    PILOT --> PROD["Production + rollback plan"]
    OBS -.->|"regressions"| CICD
```

### Model-failure triage flow (Wipro Q24)

```mermaid
flowchart TD
    A["Alert: failures or
poor accuracy"] --> B{"System failure or
quality problem?"}
    B -->|"system: errors,<br/>timeouts, outage"| S1["Check logs, dependencies,<br/>provider status, resources"]
    S1 --> S2["Retry / fallback model /<br/>roll back deployment"]
    B -->|"quality: wrong or<br/>inaccurate outputs"| Q1["Reproduce and measure<br/>on a fixed eval set"]
    Q1 --> Q2{"Data issue?<br/>drift, leakage, labels,
pipeline change"}
    Q2 -->|"yes"| Q3["Fix data / pipeline,<br/>retrain if needed"]
    Q2 -->|"no"| Q4{"Model or retrieval<br/>issue?"}
    Q4 -->|"classic ML"| Q5["Error analysis by segment,<br/>features, threshold, retrain"]
    Q4 -->|"GenAI / RAG"| Q6["Check retrieval, chunking,<br/>prompts, grounding;
add guardrails"]
    Q3 --> V["Validate fix on eval set"]
    Q5 --> V
    Q6 --> V
    S2 --> M["Monitor and document<br/>root cause"]
    V --> M
```
