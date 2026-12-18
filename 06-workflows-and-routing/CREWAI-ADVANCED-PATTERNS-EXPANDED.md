# CrewAI Advanced Patterns — Expanded

> Builds on the core worked patterns. Sources: Telusko CrewAI sessions + d-hackmt Agentic-Rag-Crew-Ai.

---

## 1. Knowledge / RAG Tool Pattern

```python
from crewai_tools import PDFSearchTool
pdf_tool = PDFSearchTool(pdf="policy.pdf")
agent = Agent(..., tools=[pdf_tool])
```

Or custom retrieval tool that calls your vector store.

## 2. Guardrails

```python
def validate_output(output: str) -> tuple[bool, str]:
    if len(output) < 20:
        return False, "Too short"
    return True, output

task = Task(..., guardrail=validate_output)
```

## 3. Flow with Persistence

```python
class MyFlow(Flow):
    @start()
    def begin(self):
        return {"step": 1}

# @persist can keep state across runs (see Telusko Flows)
```

## 4. Document + Web Fallback (inspired by d-hackmt)

- First tool: search uploaded documents
- If empty or low relevance: fall back to web search tool
- Final agent synthesizes

## 5. Structured Multi-step Crew

Researcher → Analyst → Writer, each with `output_pydantic` so the next task receives clean data.

## Mapping to Priority Projects
- Document + web fallback → useful extension of Project 1 knowledge
- Hierarchical crew → optional multi-specialist version
- Flow router → category-based support handling

Related: [CREWAI-CORE-PATTERNS-WORKED.md](CREWAI-CORE-PATTERNS-WORKED.md)
