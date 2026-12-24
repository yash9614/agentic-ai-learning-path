# CrewAI: Crews, Tools, Knowledge, Guardrails & Flows

> Source: [telusko-aliens/agentic-ai-engineering-with-python](https://github.com/telusko-aliens/agentic-ai-engineering-with-python) — `CrewAI Fundamentals 27-11-2026`, `CrewAI Advanced 29-11-2026`, `CrewAI Class 06-12-2026`, `CrewAI Flows 12-12-2026`, `CrewAI Project 13-12-2026`.

CrewAI is a **role-based multi-agent** framework. **Agents** have roles, goals and backstories; **tasks** describe work; a **crew** runs tasks with a **process**. **Flows** add event-driven orchestration with state, branching and persistence.

## 1. Core building blocks

| Piece | Role |
|-------|------|
| `Agent` | A role (researcher, writer, support specialist) with goal, backstory, tools, LLM |
| `Task` | A description of work assigned to an agent, with expected output |
| `Crew` | Agents + tasks + process |
| `Process.sequential` | Tasks run in order; each can use earlier results |
| `Process.hierarchical` | A manager delegates tasks to agents |
| `allow_delegation` | Whether an agent may hand work to others |

The fundamentals session builds: one agent + one task → a research and writer crew that writes `article.md` → sequential process → delegation settings.

## 2. Tools in CrewAI

- Custom tools with `@tool("Get Course Price")` from `crewai.tools`.
- Built-in tools from `crewai_tools`: `FileReadTool` (read a policy file), `SerperDevTool` (web search, needs `SERPER_API_KEY`), `PDFSearchTool`.
- Tools can be attached to agents or tasks.

## 3. Structured output and guardrails

```python
class CourseRecommendation(BaseModel):
    course: str
    reason: str

task = Task(
    description="Recommend a course for {topic}",
    expected_output="A course recommendation",
    agent=advisor,
    output_pydantic=CourseRecommendation,
    guardrail=validate_course,
    guardrail_max_retries=3,
)
```

- `output_pydantic` (or `output_json`) makes task output structured.
- A **guardrail** is a function that checks task output and returns whether it is valid (and feedback). `guardrail_max_retries` limits retries when validation fails.
- The advanced session validates things like word count, then combines structured output with a guardrail.

## 4. Hierarchical crews

- `process=Process.hierarchical` with `manager_llm="gpt-4o-mini"` lets CrewAI create a manager.
- Or define a **custom manager agent** and pass `manager_agent=manager`.
- Use hierarchical crews when work needs planning and review; sequential crews are simpler and cheaper for fixed pipelines.

## 5. Memory and knowledge

| Feature | What it does |
|---------|--------------|
| `memory=True` on the crew | Lets the crew remember across tasks/runs |
| Memory storage path | Configure where memory is stored locally |
| `StringKnowledgeSource` | Knowledge from a string |
| `TextFileKnowledgeSource`, `PDFKnowledgeSource`, `CSVKnowledgeSource` | Knowledge from files |
| `embedder` config | Choose the embedding model for knowledge |
| `PDFSearchTool` / custom Chroma search tool | RAG as a tool the agent calls |

Two RAG styles appear:

1. **Knowledge sources** — CrewAI ingests and retrieves internally.
2. **RAG tool** — you build a Chroma store (`agentic21rag.py`) and expose `search_knowledge` as a `@tool` (`agentic21ragp2.py`), giving you control over chunking, IDs and retrieval.

The education advisor mini project (`agentic22miniproject.py`) combines a hierarchical crew, custom manager, course tools, web search, structured output and guardrails.

## 6. CrewAI Flows

Flows orchestrate steps with events.

| Decorator / helper | Meaning |
|--------------------|---------|
| `@start()` | Entry step |
| `@listen(step)` | Run after another step finishes; receives its return value |
| `@router(step)` | Return a label that selects a branch |
| `@listen("label")` | Run when the router returns that label |
| `and_(a, b)` | Continue when **all** listed steps finish |
| `or_(a, b)` | Continue when **any** listed step finishes |
| `@persist()` | Save flow state (SQLite) so it can resume by ID |
| `@human_feedback(...)` | Pause for human review; outcomes routed to listeners |

```mermaid
flowchart TD
    S[receive_order<br/>@start] --> P[process_payment]
    S --> I[check_inventory]
    P --> R{decide_order<br/>@router and_}
    I --> R
    R -->|ship| SH[ship_order]
    R -->|cancel| C[cancel_order]
    SH --> F[finalize_order<br/>or_]
    C --> F
```

### State

- **Unstructured:** `self.state["product"] = "Laptop"` — a dict.
- **Structured:** `class OrderFlow(Flow[OrderState])` with a Pydantic model; `ConfigDict(validate_assignment=True)` validates values when assigned; `flow.state.model_dump_json()` prints it.

### Flows that drive crews

`agentic28.py` runs a research crew, stores `result.raw` in state, runs a writing crew with that research, and saves `article.md`. Flows provide control (order, branching, persistence); crews provide agent collaboration.

### Human-in-the-loop

- `agentic29hitl.py`: a router asks `Approve refund? (yes/no)` and routes to `approved` or `rejected`.
- `agentic30hitlfeedback.py`: `@human_feedback` collects reviewer feedback and an LLM maps it to `approved`, `rejected`, or `needs_revision`, with `default_outcome="needs_revision"`.

Console `input()` works for demos only. Production HITL needs durable state and asynchronous approvals.

### Persistence

```python
@persist()
class CounterFlow(Flow[CounterState]):
    @start()
    def increment_counter(self):
        self.state.counter += 1
        return self.state.counter

flow.kickoff(inputs={"id": previous_id})   # resume saved state
print(flow.state.id)
```

## 7. Full-stack CrewAI support project

`CrewAI Project 13-12-2026/crewai-fullstack-teluskoproject` combines:

- **FastAPI backend** (`main.py`) with crews (`crews.py`) and a support flow (`support_flow.py`).
- **Postgres + pgvector** via Docker Compose; `ingest.py` loads `knowledge/` policy files.
- **RAG service**, **refund rules service**, and agent **tools**.
- **React frontend** (Vite).

The support flow classifies the request with a classification crew (structured output), then a `@router` returns `refund`, `technical`, or `general`, and each branch runs its own crew.

```mermaid
flowchart TD
    U[Customer question] --> CL[Classification crew<br/>structured category]
    CL --> R{router}
    R -->|refund| RF[Refund crew<br/>+ refund rules]
    R -->|technical| TE[Technical crew<br/>+ RAG]
    R -->|general| GE[General crew]
    RF --> OUT[Support response]
    TE --> OUT
    GE --> OUT
```

## 8. CrewAI vs LangGraph

| | CrewAI | LangGraph |
|--|--------|-----------|
| Abstraction | Roles, tasks, crews, flows | State graph: nodes, edges, reducers |
| Control | High-level, quick multi-agent setup | Fine-grained control of state and loops |
| Orchestration | Flows: `@start`, `@listen`, `@router` | Conditional edges, `Command`, `Send` |
| Best for | Role-based collaboration and pipelines | Custom agent loops, HITL, complex state |

## Reference code issues worth noticing

- `agentic25sstate.py` contains the imports and class definitions **pasted twice**, and the first copy uses `self.state.quanity` (typo). The second definition replaces the first at import time, so the typo is not reached, but duplicated code makes the file fragile and confusing to debug. Keep one clean definition.
- Keyword-based routing in support flows should be tested on varied user wording.

## Practice

- [ ] Build a sequential research → writer crew.
- [ ] Add a custom tool and a guardrail with retries.
- [ ] Convert the crew to hierarchical with a custom manager.
- [ ] Build a flow with `@router` and `and_`/`or_` joins.
- [ ] Add `@persist()` and resume a flow by ID.
- [ ] Study the full-stack support project's flow and routing.

## Interview Questions

1. What are Agent, Task, Crew and Process in CrewAI?
2. Sequential vs hierarchical process?
3. What is a guardrail, and how do retries work?
4. Knowledge sources vs a RAG tool?
5. What do `@start`, `@listen`, `@router`, `and_` and `or_` do in Flows?
6. How does `@persist()` support long-running flows?

**Next:** [Diagrams & Decision Matrices](../08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md)


---

## 9. Groq / open-weight LLM configuration and a runnable example

CrewAI reaches providers through LiteLLM-style model names. For Groq, prefix the model with `groq/` and set `GROQ_API_KEY`:

```python
import os
from crewai import LLM, Agent

llm = LLM(model=os.getenv("CREWAI_MODEL", "groq/llama-3.3-70b-versatile"), temperature=0.2)
agent = Agent(role="Course Researcher", goal="Find the right course.",
              backstory="You know the catalog.", llm=llm)

# Local alternative: an Ollama or vLLM server hosting a Hugging Face model
# llm = LLM(model="ollama/llama3.1", base_url="http://localhost:11434")
```

For hierarchical crews, pass the same kind of model as `manager_llm`. A runnable example that builds a two-agent sequential crew with a custom tool, plus a `Flow` with `@start`, `@router` and `@listen`, is [`examples/review-gaps/crewai_crew_and_flow.py`](../examples/review-gaps/crewai_crew_and_flow.py) (verified with CrewAI 1.15.54; the flow runs offline, the crew calls Groq only when `GROQ_API_KEY` is set).
