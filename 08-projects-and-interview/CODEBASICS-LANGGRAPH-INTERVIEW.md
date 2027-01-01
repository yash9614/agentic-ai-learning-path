# LangGraph Interview Questions — Codebasics

Eight questions from the one-page **LangGraph Interview Questions** sheet by [Codebasics](https://codebasics.io). The sheet lists questions only; the answers here are original. Three questions have new answers below, three existing answers were expanded, and two were already covered.

## Runnable example

```bash
cd examples/langgraph-support-interview
uv sync
uv run --locked python support_demo.py
```

The [support demo](../examples/langgraph-support-interview/support_demo.py) runs offline with synthetic data and checks deterministic pricing, FAQ and order routing, human review, and isolation between customers. To try only the pricing agent with an open-weight model on Groq, set `GROQ_API_KEY` in your environment and run the same script with `--live`.

## Coverage

| PDF # | Question | Status | Where to read the answer |
| --- | --- | --- | --- |
| 1 | In an agent workflow modeled as a graph, what do nodes, edges, and state represent? Explain each with a simple example. | Already covered | [LangGraph Basics — Core Concepts](../02-langgraph-basics/README.md#core-concepts) and the [state, nodes and edges example](../02-langgraph-basics/examples/01_state_nodes_edges.py) |
| 2 | What problem does LangGraph solve that a simple LangChain sequence cannot? | Existing answer expanded | [TCS 9 — LangChain vs LangGraph](TCS-APPLIED-AI-ENGINEER-INTERVIEW.md#9-langchain-vs-langgraph--when-would-you-choose-each) |
| 3 | What is "state" in LangGraph, and why is explicit state management important? | Existing answer expanded | [TCS 4 — Conversation state](TCS-APPLIED-AI-ENGINEER-INTERVIEW.md#4-how-do-you-manage-conversation-state-in-langgraph) |
| 4 | How do you expose an external capability (API, database, calculation) to an LLM-based agent in a safe and structured way? | Already covered | [Tool-calling answers Q25–Q28](DEBUGGING-SCENARIOS.md#part-c--langchain--agentic-questions-from-the-telusko-course), [Q34, Q35 and Q37](DEBUGGING-SCENARIOS.md#part-c--langchain--agentic-questions-from-the-telusko-course) and the [tool safety checklist](DIAGRAMS-AND-DECISION-MATRICES.md#6-tool-safety-checklist) |
| 5 | You are building an AI assistant for an e-commerce website. Users often ask for the total price of their order including tax. Since the calculation must be accurate, how would you design this capability so the assistant does not rely on the model's reasoning alone? | New answer | [PDF 5 — Deterministic order total](#pdf-5--deterministic-order-total-including-tax) |
| 6 | A customer is chatting with a support assistant about an order issue. The conversation is paused because the system is waiting for a human agent to review the case. Later, the customer comes back and continues the chat. How does the system make sure the conversation resumes from the correct point and not from another customer's session? | Existing answer expanded | [Q264 — thread_id and users](DEBUGGING-SCENARIOS.md#langgraph-mechanics), together with Q260 |
| 7 | Users report slow responses in production. How would you use LangSmith to debug performance issues? | New answer | [PDF 7 — LangSmith latency debugging](#pdf-7--debugging-slow-production-responses-with-langsmith) |
| 8 | You are building a customer-support agent that answers FAQs, calls tools for order status, and escalates to a human when confidence is low. How would you design the nodes, state, and conditional routing? | New answer | [PDF 8 — Customer-support agent design](#pdf-8--customer-support-agent-with-routing-and-human-review) |

The source sheet contains no project list. Its scenarios are already practised in the two [priority projects](../PROJECTS.md): the support-ticket triage agent and its human-approval variant.

## New answers

### PDF 5 — Deterministic order total including tax

**Tags:** tools, deterministic business rules

**Interview answer.** I would give the agent a read-only tool that accepts only an order ID. The server takes the authenticated customer from runtime context, loads that customer's order, and reads prices, discounts and tax rules from the order or pricing system. The tool computes the total with `Decimal` or integer minor units and applies a defined rounding rule. The model then explains the returned breakdown and never calculates or supplies the amounts itself. If every pricing question must use this path, route those questions to a fixed graph node so the model cannot skip the calculation.

**Illustrative example.** Two items at ₹499.50 and one at ₹201.00 give a subtotal of ₹1,200.00. After a ₹100.00 discount, ₹1,100.00 is taxable. At an assumed 18% tax rate, tax is ₹198.00 and the total is ₹1,298.00. These are synthetic values; real tax rules depend on the product and jurisdiction.

**Details.**

- Use `create_agent` with a `@tool` and inject the customer through `ToolRuntime`, so the model-visible schema contains only `order_id`. Return the same "not found" message when the order does not exist or belongs to someone else.
- If the order ID is missing, ask the customer for it. If the pricing service fails or times out, say the total is unavailable rather than estimating it.
- For checkout, use the backend quote as the source of truth, return amounts as strings or minor units, and display that stored quote. Check that the final reply matches the tool result.
- Unit-test discounts, rounding boundaries, missing orders and cross-customer access. The [demo](../examples/langgraph-support-interview/support_demo.py) covers several of these cases.

See also [deterministic refund rules](DEBUGGING-SCENARIOS.md#production-approvals-and-deterministic-rules).

### PDF 7 — Debugging slow production responses with LangSmith

**Tags:** LangSmith, observability, performance

**Interview answer.** First I would check LangSmith monitoring to see when latency rose and whether it affects typical requests or only the tail, such as P99. Then I would filter for slow traces, for example `gt(latency, "5s")`, and compare several of them with normal traces. Inside each trace I would find the slowest child run on the critical path: model, retrieval or tool. I would check token counts, repeated loops, retries and rate-limit errors, and group the findings by model or release using tags and metadata. After fixing the cause, I would re-run the same evaluation set to confirm latency improved without reducing answer quality.

**Where to look.**

| What the trace shows | Likely cause | Fix to try |
| --- | --- | --- |
| One long model run | Large prompt, long output, reasoning overhead or provider delay | Trim history and retrieved context, limit output, use a smaller model for simple steps, stream the final answer |
| Many model runs in sequence | Repeated tool loops or unnecessary grading | Cap steps, remove redundant checks, route simple questions directly |
| Slow retrieval or tool run | Slow database query or external API | Optimize the query, add timeouts, cache repeated read-only results, run independent calls in parallel |
| Retries, 429 errors or fallback models | Rate limits or an unhealthy dependency | Use bounded backoff and backpressure, reduce unnecessary calls |
| Gaps between traced runs | Untraced custom code, queueing or cold starts | Wrap custom functions with `@traceable` and compare with application and gateway logs |

**Illustrative example.** A support request might call the model to classify the question, then retrieve an FAQ, then call the model again. If the retriever dominates, changing the model will not solve the main problem. If the model dominates, separate the wait before the first token from the time spent generating the rest of the answer.

**Details.** Parent-run durations include their children, so do not add parent and child times together; parallel children overlap as well. Streaming improves how quickly the user sees a response, not necessarily the total completion time. Compare latency with the application's own end-to-end timing, because queues or authentication before the traced call may be outside the trace. Keep sensitive customer data out of uploaded traces, or redact it before sending.

References: [LangSmith trace query syntax](https://docs.langchain.com/langsmith/trace-query-syntax), [LangSmith view traces](https://docs.langchain.com/langsmith/view-traces), and this repo's [LLM observability guide](../06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md).

### PDF 8 — Customer-support agent with routing and human review

**Tags:** LangGraph, system design, human-in-the-loop

**Interview answer.** I would start with a `classify` node that uses structured output to return the intent and a confidence signal. State would hold the messages, current intent, confidence, order ID, retrieved evidence, draft answer and escalation reason. A conditional edge sends FAQs to a retrieval node and order questions to an authorized order-lookup node, while unknown or low-confidence requests go straight to `review`. After each answering node, another conditional edge sends the draft to the customer only if it is supported by evidence; otherwise the graph calls `interrupt()` in the review node. A durable checkpointer keeps each conversation separate under its own `thread_id`, and the server authorizes every access.

```mermaid
flowchart TD
    START([Start]) --> C[classify]
    C -->|FAQ| F[faq: retrieve and draft]
    C -->|Order status| O[order: authorized lookup]
    C -->|Low confidence, unknown, asks for human| R[review: interrupt]
    F -->|Supported| S[send]
    O -->|Supported| S
    F -->|Missing evidence or error| R
    O -->|Missing order or error| R
    R -->|Command resume from reviewer| S
    S --> END([End])
```

**State and nodes.**

| Item | Purpose |
| --- | --- |
| `messages` with `add_messages` | Conversation history across turns |
| `intent`, `confidence`, `order_id` | Inputs to routing for the current turn |
| Retrieved evidence, draft, escalation reason | Lets the graph decide whether to answer automatically and gives the reviewer context |
| `classify` | Classify with a Pydantic schema; classification errors, unknown intents and explicit requests for a human escalate |
| `faq` | Retrieve from the knowledge base and draft a cited answer only when relevant evidence exists |
| `order` | Look up the order using the authenticated customer from runtime context, with a timeout |
| `review` | Pause with `interrupt()`; an authorized reviewer resumes with `Command(resume=...)` |
| `send` | Save and return the final answer |

**Details.**

- An LLM's self-reported confidence is not a calibrated probability. Combine it with retrieval scores, grounding checks and tool errors, and choose the threshold on a labeled set. The demo uses 0.7 only as an illustration.
- Reset per-turn fields at the start of each new message, because a checkpointed thread also retains fields from the previous turn.
- Keep secrets and the authenticated customer ID out of model-controlled input; pass the customer as runtime context.
- While a case is paused, queue new customer messages or tell the customer the case is under review, instead of starting a new run on that thread.
- Persist the mapping from conversation to owner in the application database. Use `PostgresSaver` for a multi-worker production service.
- Evaluate routing accuracy, grounding, correct escalations and missed escalations on labeled cases. Track escalation rate and latency per route in LangSmith.

The [offline demo](../examples/langgraph-support-interview/support_demo.py) implements this graph with keyword rules in place of an LLM, so every route can be tested without an API key.
