# Industry Practices for Agentic AI (Interview-Focused)

A practical, up-to-date guide distilled from the Telusko Agentic AI Engineering with Python materials and current industry patterns.

Focus: what interviewers and production teams actually care about.

---

## 1. Agent Design Patterns That Matter

| Pattern | When to use | Interview point |
|---------|-------------|-----------------|
| **ReAct** | Most tool-using agents | Reason → Act → Observe loop. Always mention max iterations. |
| **Supervisor** | Multi-agent coordination | One agent routes work to specialists. |
| **Handoffs** | Sequential specialist work | Each agent finishes and passes control. |
| **Map-Reduce** | Parallel processing of many items | Use `Send` in LangGraph. |
| **Human-in-the-loop** | High-stakes or irreversible actions | Interrupt + resume with checkpointer. |

**Industry rule:** Prefer the simplest pattern that solves the problem. Over-engineering multi-agent systems is a common failure mode.

---

## 2. Production Concerns Interviewers Expect You to Mention

### Cost & Latency
- Cache embeddings and repeated tool results
- Use smaller models for routing / classification
- Set max iterations and timeouts
- Stream responses where possible

### Reliability
- Structured outputs (Pydantic / JSON schema) instead of free-text parsing
- Retries with backoff for external tools
- Clear failure states and fallbacks
- Deterministic tool arguments where possible

### Observability
- Trace every agent step (LangSmith or equivalent)
- Log tool calls, inputs, outputs, and token usage
- Track success rate, latency, and cost per request

### Safety
- Least-privilege tools
- Human approval for side effects (payments, emails, deletions)
- Input validation and prompt-injection defenses
- Scope memory and data by user / tenant

---

## 3. MCP & A2A (Current Industry Direction)

**MCP (Model Context Protocol)**
- Standardized way for agents to use tools and resources
- Tools = actions, Resources = data, Prompts = reusable templates
- Interview line: “MCP lets me expose tools once and use them from any agent or client that speaks the protocol.”

**A2A (Agent-to-Agent)**
- Agents discover and call other agents via Agent Cards
- Authentication, scopes, and skill-level permissions matter
- Interview line: “A2A is useful when different teams own different agents and they need to collaborate securely.”

---

## 4. Evaluation (What Good Teams Do)

- **Unit tests** for tools and individual nodes
- **Trajectory evaluation** — did the agent take the right steps?
- **Outcome evaluation** — did it produce the correct final result?
- **LLM-as-judge** for open-ended answers (with clear rubrics)
- **RAGAS or equivalent** for retrieval quality (Faithfulness, Answer Relevancy, Context Precision/Recall)

Interview line:  
“I evaluate both the path the agent took and the final answer. For RAG I also measure whether the answer is grounded in the retrieved context.”

---

## 5. Common Interview Questions with Strong Answers

**Q: How do you prevent an agent from looping forever?**  
A: Max iteration limit, timeout, detection of repeated tool calls, and clear stopping conditions in the prompt or graph.

**Q: When would you use a multi-agent system vs a single agent?**  
A: Multi-agent when tasks are truly specialized and benefit from separation of concerns. Single agent is simpler, cheaper, and easier to debug for most use cases.

**Q: How do you handle tool errors?**  
A: Retry transient failures, return clear error messages to the agent so it can decide the next step, and have a fallback path for permanent failures.

**Q: What is the difference between short-term and long-term memory?**  
A: Short-term is the conversation state (usually a checkpointer). Long-term is persistent knowledge about the user or domain that survives across conversations.

**Q: How would you add human approval for a sensitive action?**  
A: Use a checkpointer, interrupt the graph before the sensitive node, wait for human input, then resume with the decision.

**Q: How do you control cost in an agentic system?**  
A: Smaller models for routing, caching, max iterations, cheaper models for simple steps, and monitoring token usage per request.

---

## 6. What Interviewers Like to Hear

- You think about **failure modes** and edge cases
- You prefer **observability** and evaluation over pure prompt engineering
- You understand **trade-offs** (simplicity vs sophistication, cost vs quality)
- You can explain **when not to use** agents or multi-agent systems
- You care about **security and least privilege** for tools

---

## 7. Quick Industry Checklist

- [ ] Clear stopping conditions and max iterations
- [ ] Structured outputs for tool arguments and final answers
- [ ] Tracing and logging of every step
- [ ] Human-in-the-loop for irreversible actions
- [ ] Evaluation of both trajectory and outcome
- [ ] Cost and latency monitoring
- [ ] Least-privilege tools and input validation

---

*This guide complements the existing interview banks in [INTERVIEW-QUESTIONS.md](../INTERVIEW-QUESTIONS.md) and [08-projects-and-interview/](../08-projects-and-interview/).*
