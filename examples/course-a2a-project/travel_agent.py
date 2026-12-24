"""Travel Agent: a LangGraph agent that calls the Weather and Hotel agents over A2A."""

import asyncio
import os

import httpx
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import get_artifact_text, new_text_message
from a2a.types import Role, SendMessageRequest, TaskState

from llm_config import langchain_llm, provider

WEATHER_URL = os.getenv("WEATHER_AGENT_URL", "http://127.0.0.1:9001")
HOTEL_URL = os.getenv("HOTEL_AGENT_URL", "http://127.0.0.1:9002")


async def send_a2a_message(url, question) -> str:
    """Discover the agent card at url, send a message, and collect the answer and final state."""
    async with httpx.AsyncClient(timeout=90) as http:
        card = await A2ACardResolver(http, url).get_agent_card()
        print(f"\n   --> asking {card.name}: {question}")
        client = await create_client(card, ClientConfig(httpx_client=http))
        message = new_text_message(question, role=Role.ROLE_USER)
        answer, state = "", ""
        async for event in client.send_message(SendMessageRequest(message=message)):
            if event.HasField("artifact_update"):
                answer += get_artifact_text(event.artifact_update.artifact)
            elif event.HasField("task"):
                state = TaskState.Name(event.task.status.state)
                for artifact in event.task.artifacts:
                    answer = answer or get_artifact_text(artifact)
            elif event.HasField("status_update"):
                state = TaskState.Name(event.status_update.status.state)
    state = state.replace("TASK_STATE_", "")
    print(f"   <-- {card.name} [{state}]: {answer}")
    return answer or f"{card.name} finished with state {state} and no answer."


@tool
async def ask_weather_agent(question: str) -> str:
    """Ask the Weather Agent a question about the weather in a city."""
    return await send_a2a_message(WEATHER_URL, question)


@tool
async def ask_hotel_agent(question: str) -> str:
    """Ask the Hotel Agent a question about hotels in a city."""
    return await send_a2a_message(HOTEL_URL, question)


def build_graph():
    tools = [ask_weather_agent, ask_hotel_agent]
    llm = langchain_llm().bind_tools(tools)
    system_prompt = SystemMessage("You are a travel agent. You don't know the weather or hotels yourself. Always ask the other agents with your tools.")

    def call_llm(state: MessagesState):
        return {"messages": [llm.invoke([system_prompt] + state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("llm", call_llm)
    builder.add_node("tools", ToolNode(tools))
    builder.add_edge(START, "llm")
    builder.add_conditional_edges("llm", tools_condition)
    builder.add_edge("tools", "llm")
    return builder.compile()


QUESTIONS = [
    "What's the weather like in Paris?",
    "Find me a cheap hotel in Tokyo.",
    "I'm going to Goa. How is the weather, and where can I stay?",
]


async def main():
    print(f"Travel Agent (LLM provider: {provider()})")
    graph = build_graph() if provider() != "offline" else None
    for question in QUESTIONS:
        print(f"\n===== YOU: {question} =====")
        if graph is not None:
            result = await graph.ainvoke({"messages": [HumanMessage(question)]})
            print(f"\nTRAVEL AGENT: {result['messages'][-1].content}")
            continue
        # Offline: deterministic routing instead of an LLM deciding which agent to ask.
        parts = []
        q = question.lower()
        if "weather" in q:
            parts.append(await send_a2a_message(WEATHER_URL, question))
        if "hotel" in q or "stay" in q:
            parts.append(await send_a2a_message(HOTEL_URL, question))
        print("\nTRAVEL AGENT (offline mode):", " ".join(parts))


if __name__ == "__main__":
    asyncio.run(main())
