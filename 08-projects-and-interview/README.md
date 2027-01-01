# 08 — Projects and Interview

This is the final stage of the [learning path](../README.md#learning-path): about 20 hours, with 10 hours for Project 1, 4 hours for Project 2 and 6 hours for interview practice.

## Priority Projects

1. [Project 1 spec — Support-Ticket Triage](PROJECT-1-SUPPORT-TRIAGE-SPEC.md)
2. [Project 2 — HITL Approval Variant](../PROJECTS.md#project-2--hitl-approval-variant)
3. [Runnable implementation of both projects](../projects/support-triage/README.md)
4. [Supporting patterns for Project 1](PROJECT-1-PATTERNS-FROM-EXTERNAL-REPOS.md)

## Interview Practice

- [Interview question bank](INTERVIEW-QUESTIONS.md)
- [Debugging scenarios](DEBUGGING-SCENARIOS.md)
- [Diagrams and decision matrices](DIAGRAMS-AND-DECISION-MATRICES.md)
- [Codebasics LangGraph interview questions](CODEBASICS-LANGGRAPH-INTERVIEW.md)
- Company sets: [JPMorgan](JPMORGAN-APPLIED-AI-ML-INTERVIEW.md), [Wipro](WIPRO-AI-ML-INTERVIEW.md), [TCS](TCS-APPLIED-AI-ENGINEER-INTERVIEW.md)

[Must-Do Projects](MUST-DO-PROJECTS.md) is the retired list of earlier practice projects; the two priority projects above come first.

## Check Your Understanding

Answer each question before opening the suggested answer.

**1. Your offline triage run scores well above the evaluation targets on tickets you wrote alongside its rules. Can you report that the agent is ready for real customers?**

<details>
<summary>Show answer</summary>

No. Report the actual numbers with the mode and dataset, and explain the limitation. Add a separate set of unseen synthetic or public tickets, and measure the LLM mode separately if you enable it.

</details>

**2. You tune prompts and keywords repeatedly on the same labeled tickets. How can this make the evaluation misleading?**

<details>
<summary>Show answer</summary>

The system gradually adapts to those tickets, so the score becomes optimistic. Keep some labeled tickets aside for a final evaluation, and never ingest evaluation tickets into the knowledge base.

</details>

**3. The tracer is enabled globally, and a request might contain a real customer's message. What additional safeguard does the project use?**

<details>
<summary>Show answer</summary>

Tracing also requires the request's `synthetic` flag, which defaults to false. Datasets uploaded for evaluation must likewise be marked synthetic. Keep real customer data out of traces and evaluation datasets.

</details>

**4. Two reviewers approve and reject the same pending ticket at the same time. What behavior would you want from the resume endpoint?**

<details>
<summary>Show answer</summary>

Only one decision should process the ticket. The project uses locks per ticket and rejects concurrent requests, or attempts to resume a ticket that is no longer pending, with HTTP 409. A repeated or late request must not apply a second action.

</details>

More practice: [Interview question bank](INTERVIEW-QUESTIONS.md) · [Debugging scenarios](DEBUGGING-SCENARIOS.md).
