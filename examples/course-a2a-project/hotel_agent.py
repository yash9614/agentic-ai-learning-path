"""Hotel Agent: a CrewAI agent behind an A2A AgentExecutor (port 9002)."""

import os

import uvicorn
from crewai import Agent, Crew, Task
from crewai.tools import tool
from starlette.applications import Starlette

from a2a.helpers import new_task_from_user_message, new_text_message, new_text_part
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill

from llm_config import crewai_llm, provider

HOTELS = {
    "paris": "Hotel Lumiere ($180/night), Seine Stay ($120/night)",
    "tokyo": "Sakura Inn ($150/night), Shibuya Pods ($60/night)",
    "new york": "Central Park Hotel ($300/night), Brooklyn Bunks ($90/night)",
    "goa": "Beach Shack Resort ($70/night), Palm Villa ($140/night)",
}


@tool("find_hotels")
def find_hotels(city: str) -> str:
    """Find hotels in a city, with their price per night."""
    return HOTELS.get(city.lower(), "No hotels found in this city.")


def build_agent() -> Agent:
    return Agent(
        role="Hotel Agent",
        goal="Find hotels for travellers.",
        backstory="You know hotels. Always use the find_hotels tool.",
        tools=[find_hotels],
        llm=crewai_llm(),
    )


async def answer(question: str) -> str:
    if provider() == "offline":
        city = next((c for c in HOTELS if c in question.lower()), "")
        return f"(offline mode) Hotels in {city or 'unknown city'}: {find_hotels.run(city=city)}"
    hotel_agent = build_agent()
    crew_task = Task(description=question, expected_output="One or two short sentences.", agent=hotel_agent)
    crew = Crew(agents=[hotel_agent], tasks=[crew_task], tracing=False)
    result = await crew.kickoff_async()
    return result.raw


agent_card = AgentCard(
    name="Hotel Agent",
    description="Finds hotels in a city, with prices per night.",
    version="1.0.0",
    supported_interfaces=[AgentInterface(url=os.getenv("HOTEL_AGENT_URL", "http://127.0.0.1:9002"), protocol_binding="JSONRPC", protocol_version="1.0")],
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    skills=[AgentSkill(id="find_hotels", name="Find hotels", description="Hotels in a city.", tags=["hotels"])],
)


class HotelAgentExecutor(AgentExecutor):
    async def execute(self, context, event_queue):
        question = context.get_user_input()
        task = new_task_from_user_message(context.message)
        await event_queue.enqueue_event(task)  # SUBMITTED
        updater = TaskUpdater(event_queue, task.id, task.context_id)
        await updater.start_work()  # WORKING
        try:
            text = await answer(question)
        except Exception as error:
            await updater.failed(new_text_message(f"Hotel lookup failed: {type(error).__name__}", task_id=task.id, context_id=task.context_id))
            return
        await updater.add_artifact([new_text_part(text)])
        await updater.complete()  # COMPLETED

    async def cancel(self, context, event_queue):
        raise NotImplementedError


handler = DefaultRequestHandler(agent_executor=HotelAgentExecutor(), task_store=InMemoryTaskStore(), agent_card=agent_card)
app = Starlette(routes=create_agent_card_routes(agent_card) + create_jsonrpc_routes(handler, rpc_url="/"))

if __name__ == "__main__":
    print(f"Hotel Agent starting (LLM provider: {provider()})")
    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("HOTEL_AGENT_PORT", "9002")))
