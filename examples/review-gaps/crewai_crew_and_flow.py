"""CrewAI basics: agents, tasks, a sequential crew, a custom tool, and a Flow with a router.

Needs:  pip install crewai
Env:    GROQ_API_KEY (CrewAI reaches Groq through LiteLLM with the "groq/" prefix)
        CREWAI_MODEL overrides the model (default: groq/llama-3.3-70b-versatile)

Without GROQ_API_KEY the script builds the objects and prints their structure, but does not call a model.
Run:  python crewai_crew_and_flow.py
"""
import os

from crewai import LLM, Agent, Crew, Process, Task
from crewai.flow.flow import Flow, listen, router, start
from crewai.tools import tool
from pydantic import BaseModel


@tool("course_catalog")
def course_catalog(topic: str) -> str:
    """Look up courses that match a topic."""
    catalog = {
        "rag": "Generative AI with LangChain (RAG, agents) - INR 4999",
        "agents": "Agentic AI Engineering with Python - INR 5999",
    }
    return catalog.get(topic.lower(), "No matching course.")


def build_llm() -> LLM:
    return LLM(model=os.getenv("CREWAI_MODEL", "groq/llama-3.3-70b-versatile"), temperature=0.2)


def build_crew() -> Crew:
    llm = build_llm()
    researcher = Agent(
        role="Course Researcher",
        goal="Find the right course for the learner's topic.",
        backstory="You know the course catalog well and always use the course_catalog tool.",
        tools=[course_catalog],
        llm=llm,
        verbose=False,
    )
    writer = Agent(
        role="Advisor",
        goal="Write a short, friendly recommendation.",
        backstory="You turn research notes into a clear recommendation.",
        llm=llm,
        verbose=False,
    )
    research = Task(
        description="Find a course about {topic}.",
        expected_output="Course name and price.",
        agent=researcher,
    )
    recommend = Task(
        description="Recommend the course found by the researcher for {topic}, in 2 sentences.",
        expected_output="A 2-sentence recommendation.",
        agent=writer,
        context=[research],  # receives the research task's output
    )
    return Crew(agents=[researcher, writer], tasks=[research, recommend],
                process=Process.sequential, verbose=False)


class TicketState(BaseModel):
    text: str = ""
    category: str = ""
    result: str = ""


class TicketFlow(Flow[TicketState]):
    """Deterministic routing around crews: classify, then branch."""

    @start()
    def classify(self):
        text = self.state.text.lower()
        self.state.category = "refund" if "refund" in text else "general"
        return self.state.category

    @router(classify)
    def route(self):
        return self.state.category

    @listen("refund")
    def handle_refund(self):
        # In production: deterministic eligibility rules, then human approval.
        self.state.result = "Refund request: check eligibility rules, then queue for approval."

    @listen("general")
    def handle_general(self):
        self.state.result = "General request: answer from the knowledge base."


def main():
    crew = build_crew()
    print("crew agents:", [a.role for a in crew.agents])
    print("crew tasks:", [t.description for t in crew.tasks], "process:", crew.process)

    for text in ("I want a refund for my course", "How do I reset my password?"):
        flow = TicketFlow()
        flow.kickoff(inputs={"text": text})
        print(f"flow: {text!r} -> {flow.state.category}: {flow.state.result}")

    if os.getenv("GROQ_API_KEY"):
        print(crew.kickoff(inputs={"topic": "rag"}))
    else:
        print("GROQ_API_KEY not set: skipping crew.kickoff().")


if __name__ == "__main__":
    main()
