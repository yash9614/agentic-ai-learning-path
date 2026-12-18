# CrewAI Core Patterns — Worked Reference

> Practical patterns to raise CrewAI coverage.

---

## 1. Basic Crew (Sequential)

```python
from crewai import Agent, Task, Crew, Process

researcher = Agent(role="Researcher", goal="Find facts", backstory="Expert researcher")
writer = Agent(role="Writer", goal="Write clearly", backstory="Clear writer")

task1 = Task(description="Research {topic}", agent=researcher, expected_output="Bullet facts")
task2 = Task(description="Write a short summary", agent=writer, expected_output="Paragraph")

crew = Crew(agents=[researcher, writer], tasks=[task1, task2], process=Process.sequential)
result = crew.kickoff(inputs={"topic": "LangGraph"})
```

## 2. Hierarchical Process

```python
manager = Agent(role="Manager", goal="Delegate", backstory="Experienced manager", allow_delegation=True)
crew = Crew(..., process=Process.hierarchical, manager_agent=manager)
```

## 3. Custom Tool

```python
from crewai.tools import tool

@tool("Search Policy")
def search_policy(query: str) -> str:
    """Search internal policy documents."""
    return "Policy excerpt..."

agent = Agent(..., tools=[search_policy])
```

## 4. Structured Output

```python
from pydantic import BaseModel

class Recommendation(BaseModel):
    category: str
    action: str

task = Task(..., output_pydantic=Recommendation)
```

## 5. Flow with Router

```python
from crewai.flow.flow import Flow, start, listen, router

class SupportFlow(Flow):
    @start()
    def classify(self):
        return {"category": "billing"}

    @router(classify)
    def route(self):
        return self.state["category"]

    @listen("billing")
    def handle_billing(self):
        return "Billing response"
```

## 6. Knowledge / RAG Style

Use `PDFSearchTool` or a custom retrieval tool so agents answer from documents instead of guessing.

---

## When to Prefer CrewAI vs LangGraph

| Need | Prefer |
|------|--------|
| Fast role-based collaboration | CrewAI |
| Fine-grained state, reducers, interrupts, Send/Command | LangGraph |
| Event-driven @start/@listen/@router | CrewAI Flows |
| Durable HITL + complex checkpointing | LangGraph |

## Checklist
- [ ] Sequential research + writer crew
- [ ] Hierarchical crew with manager
- [ ] Custom tool
- [ ] Structured Pydantic output
- [ ] Simple Flow with router
- [ ] One knowledge/RAG tool

Related: [CREWAI-CREWS-AND-FLOWS.md](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md)
