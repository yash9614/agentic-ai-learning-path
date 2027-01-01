# 01 — Foundations: Agents vs Agentic AI

## Core Concepts

**AI Agent**  
A system that can perceive, reason, and take actions toward a goal. Often uses tools.

**Agentic AI**  
Systems that exhibit agency: planning, multi-step reasoning, tool use, self-correction, memory, and collaboration. Goes beyond single-turn generation.

**Key distinction**  
- Generative AI = produce content  
- Agentic AI = decide *what to do* next, act, observe, and iterate

**The agent loop**  
think → act (tool or subgraph) → observe → think again  
(until a stop condition, step limit, or human interrupt)

## Course Mapping (Telusko)

- Early sessions: `Calling Your First LLM`, `Python Gaps for AI`, `Data Modeling with Pydantic`
- Agent mindset appears throughout the LangGraph and agents projects

## Transformer Foundations (for deeper understanding)

Before advanced agents, strengthen Transformer intuition:
- **sunnysavita10/Full-Stack-GenAI-Bootcamp-1.0** → `Class-09-19-Apr-Transformer-Intution` (handwritten + Notion notes PDFs)
- Continue with Class-10 and later self-attention / multi-head classes in the same bootcamp.

See full class mapping: [reference/SUNNYSAVITA-FULLSTACK-GENAI-BOOTCAMP.md](../reference/SUNNYSAVITA-FULLSTACK-GENAI-BOOTCAMP.md)

## What to Study

- PDF: `1-+AI+agents+vs+agentic+AI.pdf` (in original dump)
- PDF: `18-Agents.pdf`
- Understand the difference between a simple chain and an agent loop.

**Source materials:**  
Original repo: [D-Downloads-sagenic-ri-btcamp-with-alngjraph-and-raghen](https://github.com/yash9614/D-Downloads-sagenic-ri-btcamp-with-alngjraph-and-raghen)

## Interview Questions

1. What is the difference between an AI agent and Agentic AI?
2. Explain the ReAct pattern in simple terms.
3. Why do agents need tools?
4. What are the main components of a modern agent (brain, memory, tools, planning)?
5. When would you use a simple chain vs a full agent?
6. What stops an agent from running forever?
7. In one sentence, what problem does self-attention solve that RNNs struggled with?

## Must-Learn Takeaway

Agents are not magic. They are loops: think → act → observe → think again, with explicit control over when to stop or ask a human. Strong Transformer intuition makes the "brain" of the agent clearer.

## Related

- See the agent loop built step by step: [From-Scratch Tool Agent](../03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md)
- Diagrams and decision matrices: [Diagrams & Decision Matrices](../08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md)

## New: LangChain Core Building Blocks

[LANGCHAIN-CORE-BUILDING-BLOCKS.md](LANGCHAIN-CORE-BUILDING-BLOCKS.md) — raw HTTP vs SDK vs LangChain chat models, messages and usage metadata, prompt templates, output parsers, LCEL `|` chains, Hugging Face/Ollama models, streaming, image input, and Pydantic validation for agent data (Telusko LangChain sessions).

## New: LangChain Runnables, Document Loaders & External Retrievers

[LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md](LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md) — LangChain 1.0 package layout, Documents and metadata, the Runnable interface (`invoke`/`batch`/`stream`/async), `RunnablePassthrough` and `RunnableParallel` in RAG chains, document loaders (`load` vs `lazy_load`, JSON jq), splitter choices, vector stores, arXiv/Wikipedia/Tavily retrievers, multi-source RAG, and local Ollama RAG (Sourangshu Pal tutorials).

## Bootcamp Round 4: Customization, RAG Phases & Agentic AI

- [CUSTOMIZATION-RAG-PHASES-AND-AGENTIC-AI.md](CUSTOMIZATION-RAG-PHASES-AND-AGENTIC-AI.md) — prompt engineering vs fine-tuning vs RAG (pros, cons, best for), why RAG and its business impact, the three RAG architecture phases, and AI agents vs agentic AI.

## Runnable Examples

- [examples/01_lcel_and_structured.py](examples/01_lcel_and_structured.py) — LCEL chains, streaming, structured output

## Check Your Understanding

Answer each question before opening the suggested answer.

**1. Every support ticket must be summarized, given a category, and saved to a record, always in that order. You then get a ticket that refers to several previous orders. Which tasks would you keep as a chain?**

<details>
<summary>Show answer</summary>

Keep the fixed summary → category → save sequence as a chain, because its steps are predictable. If gathering context from previous orders requires deciding which lookups to make based on earlier results, add an agent loop for that part, with a step limit and a way to hand off to a human.

</details>

**2. A policy assistant gives outdated answers because the company's refund policy changes every week. A separate classifier produces the right facts but in an inconsistent style. Would you solve both by fine-tuning?**

<details>
<summary>Show answer</summary>

For changing policies, use retrieval so updating the knowledge base updates the context, and the assistant can cite it. For the classifier, first try clearer prompting and structured output. Consider fine-tuning only if those are not enough and you have enough examples to justify training and retraining. See [customization options](CUSTOMIZATION-RAG-PHASES-AND-AGENTIC-AI.md).

</details>

**3. The next step in your pipeline expects a ticket's priority to be low, medium or high. The model usually returns a sentence such as "This seems urgent". What breaks, and how would you prevent it?**

<details>
<summary>Show answer</summary>

Parsing free text is brittle and can pass unexpected values downstream. Use structured output with a Pydantic schema whose priority field only allows the three values, and handle a validation failure by retrying a limited number of times or sending the ticket for review. See [LangChain core building blocks](LANGCHAIN-CORE-BUILDING-BLOCKS.md).

</details>

**4. Indexing a folder of large PDFs exhausts memory, and some of the resulting documents contain no text. What would you change before embedding them?**

<details>
<summary>Show answer</summary>

Read documents incrementally with `lazy_load()` and process them in batches instead of holding everything returned by `load()`. Drop or flag empty documents; scanned pages may contain only images and need OCR to become searchable. See [loaders and retrievers](LANGCHAIN-RUNNABLES-LOADERS-AND-RETRIEVERS.md).

</details>

More practice: [Foundational interview questions](../08-projects-and-interview/INTERVIEW-QUESTIONS.md#foundational) · [Agents and tool calling](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#agents--tool-calling).
