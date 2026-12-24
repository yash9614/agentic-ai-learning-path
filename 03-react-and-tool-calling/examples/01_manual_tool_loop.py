"""
From-scratch tool calling loop (the pattern that LangGraph later formalizes).

Shows the classic ReAct-style cycle:
  1. LLM decides to call a tool
  2. We execute the tool
  3. We feed the result back
  4. LLM produces the final answer

Run:
  export GROQ_API_KEY=...
  python 01_manual_tool_loop.py
"""

import os
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.tools import tool


@tool
def get_weather(city: str) -> str:
    """Return current weather for a city (mock)."""
    data = {
        "pune": "28°C, partly cloudy",
        "mumbai": "31°C, humid",
        "goa": "30°C, sunny",
    }
    return data.get(city.lower(), f"No data for {city}")


@tool
def calculate(expression: str) -> str:
    """Evaluate a simple math expression. Example: '15 + 27'."""
    # Safe enough for a demo; never use eval on untrusted input in production.
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "Only basic arithmetic allowed"
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as e:
        return f"Error: {e}"


def get_llm():
    if os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq
        return ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    if os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o-mini", temperature=0)
    raise SystemExit("Set GROQ_API_KEY or OPENAI_API_KEY")


def run_tool_loop(question: str, max_steps: int = 4):
    llm = get_llm()
    tools = [get_weather, calculate]
    llm_with_tools = llm.bind_tools(tools)
    tools_by_name = {t.name: t for t in tools}

    messages = [HumanMessage(content=question)]

    for step in range(max_steps):
        ai = llm_with_tools.invoke(messages)
        messages.append(ai)

        if not ai.tool_calls:
            print(f"\nFinal answer (step {step + 1}):\n{ai.content}")
            return

        for call in ai.tool_calls:
            tool = tools_by_name[call["name"]]
            result = tool.invoke(call["args"])
            print(f"  tool {call['name']}({call['args']}) → {result}")
            messages.append(
                ToolMessage(content=str(result), tool_call_id=call["id"], name=call["name"])
            )

    print("Reached max steps without a final answer.")


if __name__ == "__main__":
    run_tool_loop("What's the weather in Pune and what is 18 * 7?")
