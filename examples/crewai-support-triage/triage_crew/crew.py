"""Support-triage crew built with @CrewBase and YAML config (the layout `crewai create crew` generates).

Two tasks in sequence:
  classify_ticket  -> Classification (output_pydantic)
  draft_reply      -> Reply (output_pydantic), with classify_ticket as context,
                      checked by a guardrail that retries up to 2 times
"""


import re
from typing import Any, Literal, Tuple

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.tasks.task_output import TaskOutput
from crewai.tools import tool
from pydantic import BaseModel

ORDERS = {
    "A-1001": "Order A-1001: Pro plan, paid 3 days ago, status active.",
    "A-1002": "Order A-1002: Team plan, paid 40 days ago, status active.",
}


@tool("lookup_order")
def lookup_order(order_id: str) -> str:
    """Look up an order by its id, for example A-1001."""
    return ORDERS.get(order_id.upper(), f"No order found with id {order_id}.")


class Classification(BaseModel):
    category: Literal["billing", "technical", "refund", "general"]
    priority: Literal["low", "normal", "high"]
    reason: str


class Reply(BaseModel):
    category: Literal["billing", "technical", "refund", "general"]
    reply: str


PROMISES = re.compile(r"refund (has been|is|was) (approved|issued|processed)|money is on its way", re.I)


def reply_guardrail(output: TaskOutput) -> Tuple[bool, Any]:
    """Reject replies that promise a refund or are too long. Returning (False, message) triggers a retry."""
    reply = output.pydantic.reply if output.pydantic is not None else output.raw
    if PROMISES.search(reply):
        return False, "Do not promise or approve a refund; say the billing team will review the request."
    if len(reply.split()) > 80:
        return False, "Keep the reply under 80 words."
    return True, output.raw


def on_task_done(output: TaskOutput) -> None:
    print(f"  [callback] task finished: {output.name or output.description[:30]!r}")


@CrewBase
class TriageCrew:
    """agents_config / tasks_config are loaded from config/*.yaml by @CrewBase."""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    def __init__(self, llm):
        self.llm = llm

    @agent
    def classifier(self) -> Agent:
        return Agent(config=self.agents_config["classifier"], llm=self.llm, verbose=False)

    @agent
    def responder(self) -> Agent:
        return Agent(config=self.agents_config["responder"], llm=self.llm, tools=[lookup_order], verbose=False)

    @task
    def classify_ticket(self) -> Task:
        return Task(config=self.tasks_config["classify_ticket"], output_pydantic=Classification, callback=on_task_done)

    @task
    def draft_reply(self) -> Task:
        return Task(
            config=self.tasks_config["draft_reply"],
            output_pydantic=Reply,
            context=[self.classify_ticket()],
            guardrail=reply_guardrail,
            guardrail_max_retries=2,
            callback=on_task_done,
        )

    @crew
    def crew(self) -> Crew:
        return Crew(agents=self.agents, tasks=self.tasks, process=Process.sequential, max_rpm=30, verbose=False, tracing=False)
