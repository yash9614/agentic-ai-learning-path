# Additional Project Ideas & Concepts

> Optional extensions and concepts drawn from the external repos.  
> The two priority projects remain the main goal. These are next steps or alternatives.

---

## Additional Project Ideas

| Idea | Stack hint | Source inspiration | Why it helps |
|------|------------|--------------------|--------------|
| **Support triage + HITL** (Project 2) | LangGraph + interrupt + durable checkpointer | sourangshupal 05, d-hackmt 05-HITL | Direct follow-on to Project 1 |
| **Multi-category router agent** | LangGraph conditional edges or CrewAI Flow | d-hackmt 3-Routing, Telusko support flow | Clean routing pattern |
| **Corrective RAG knowledge bot** | Grade → rewrite → re-retrieve | d-hackmt 2-CorrectiveRAG | Improves Project 1 retrieval |
| **Document + web fallback assistant** | CrewAI or LangGraph tools | d-hackmt/Agentic-Rag-Crew-Ai | Shows hybrid knowledge |
| **Simple supervisor with 2 specialists** | LangGraph supervisor or CrewAI hierarchical | sunnysavita10 supervisor_agent, sourangshupal 09 | Multi-agent comparison |
| **Streaming chat UI over the triage API** | FastAPI streaming + minimal frontend | d-hackmt streaming notebook | Makes Project 1 demo-able |
| **Eval harness for the triage agent** | Small labeled set + Hit@K or accuracy script | sourangshupal RAGAS | Required proof for Project 1 |

---

## Concepts Still Worth Reinforcing

| Concept | Best quick source | Notes |
|---------|-------------------|-------|
| Custom reducers | Telusko highest-marks / cheapest-flight | Beyond `operator.add` |
| Durable checkpoint resume | sourangshupal 05 + Nrish Mongo example | Critical for Project 2 |
| Pre-retrieval RBAC | Telusko enterprise RAG notes | If tickets have visibility rules |
| Query rewriting for follow-ups | Telusko / sourangshupal query transforms | Multi-turn triage |
| Streaming modes | d-hackmt 1-streaming | `messages` for UI |
| Least-privilege tools | Existing security notes | Don’t give the agent every tool |
| Spec-driven development | Telusko SDD notes | Write the spec before coding Project 1 |

---

## Suggested Order After the Two Priority Projects

1. Add streaming + a tiny demo UI to Project 1
2. Implement the HITL variant (Project 2) with proof of restart survival
3. Add a real eval script and commit the numbers
4. (Optional) Turn the triage agent into a 2-specialist supervisor
5. (Optional) Compare the same flow in CrewAI

---

## Related
- [PROJECTS.md](../PROJECTS.md)
- [PROJECT-1-SUPPORT-TRIAGE-SPEC.md](../08-projects-and-interview/PROJECT-1-SUPPORT-TRIAGE-SPEC.md)
- [BEST-OF-EXTERNAL-REPOS.md](BEST-OF-EXTERNAL-REPOS.md)
- [DEEPER-EXTERNAL-PATTERNS.md](DEEPER-EXTERNAL-PATTERNS.md)
