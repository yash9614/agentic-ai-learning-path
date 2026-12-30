"""Weather Agent: a LangGraph tool-calling agent behind an A2A AgentExecutor (port 9001)."""

import os

import uvicorn
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition
from starlette.applications import Starlette

from a2a.helpers import new_task_from_user_message, new_text_part
from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill

from llm_config import langchain_llm, provider

WEATHER = {
    "paris": "18C, light rain",
    "tokyo": "24C, sunny",
    "new york": "12C, cloudy",
    "goa": "31C, sunny and humid",
}


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return WEATHER.get(city.lower(), "No weather data for this city.")


def build_graph():
    llm = langchain_llm().bind_tools([get_weather])

    def call_llm(state: MessagesState):
        return {"messages": [llm.invoke(state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("llm", call_llm)
    builder.add_node("tools", ToolNode([get_weather]))
    builder.add_edge(START, "llm")
    builder.add_conditional_edges("llm", tools_condition)
    builder.add_edge("tools", "llm")
    return builder.compile()


async def answer(question: str) -> str:
    if provider() == "offline":
        # No LLM key: pick the city by name and call the tool directly.
        city = next((c for c in WEATHER if c in question.lower()), "")
        return f"(offline mode) Weather in {city or 'unknown city'}: {get_weather.invoke({'city': city})}"
    result = await build_graph().ainvoke({"messages": [HumanMessage(question)]})
    return result["messages"][-1].content


agent_card = AgentCard(
    name="Weather Agent",
    description="Tells you the current weather in a city.",
    version="1.0.0",
    supported_interfaces=[AgentInterface(url=os.getenv("WEATHER_AGENT_URL", "http://127.0.0.1:9001"), protocol_binding="JSONRPC", protocol_version="1.0")],
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    skills=[AgentSkill(id="get_weather", name="Get weather", description="Weather for a city.", tags=["weather"])],
)


class WeatherAgentExecutor(AgentExecutor):
    async def execute(self, context, event_queue):
        question = context.get_user_input()
        task = new_task_from_user_message(context.message)
        await event_queue.enqueue_event(task)  # SUBMITTED
        updater = TaskUpdater(event_queue, task.id, task.context_id)
        await updater.start_work()  # WORKING
        try:
            text = await answer(question)
        except Exception as error:  # surface failures as FAILED, not a hung task
            await updater.failed(new_text_part_message(task, f"Weather lookup failed: {type(error).__name__}"))
            return
        await updater.add_artifact([new_text_part(text)])
        await updater.complete()  # COMPLETED

    async def cancel(self, context, event_queue):
        raise NotImplementedError


def new_text_part_message(task, text):
    from a2a.helpers import new_text_message

    return new_text_message(text, task_id=task.id, context_id=task.context_id)


handler = DefaultRequestHandler(agent_executor=WeatherAgentExecutor(), task_store=InMemoryTaskStore(), agent_card=agent_card)
app = Starlette(routes=create_agent_card_routes(agent_card) + create_jsonrpc_routes(handler, rpc_url="/"))

if __name__ == "__main__":
    print(f"Weather Agent starting (LLM provider: {provider()})")
    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("WEATHER_AGENT_PORT", "9001")))
