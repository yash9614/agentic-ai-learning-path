"""
LangChain foundations — minimal runnable examples.

Shows:
- Chat models + messages
- Prompt templates + LCEL chain
- Structured output with Pydantic
- Streaming

Run:
  export GROQ_API_KEY=...   # or OPENAI_API_KEY
  python 01_lcel_and_structured.py
"""

import os
from typing import Optional

from pydantic import BaseModel, Field


def get_llm():
    """Prefer Groq (free tier friendly); fall back to OpenAI."""
    if os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq
        return ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    if os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o-mini", temperature=0)
    raise SystemExit("Set GROQ_API_KEY or OPENAI_API_KEY")


def demo_messages_and_lcel():
    from langchain_core.messages import HumanMessage, SystemMessage
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser

    llm = get_llm()

    # 1. Raw messages
    resp = llm.invoke([
        SystemMessage(content="You are a concise assistant."),
        HumanMessage(content="What is LCEL in one sentence?"),
    ])
    print("=== Raw messages ===")
    print(resp.content)
    print("usage:", getattr(resp, "usage_metadata", None))

    # 2. LCEL chain
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Answer in exactly {style}."),
        ("human", "{question}"),
    ])
    chain = prompt | llm | StrOutputParser()

    print("\n=== LCEL chain ===")
    print(chain.invoke({"style": "one short bullet", "question": "Why use prompt templates?"}))

    # 3. Streaming
    print("\n=== Streaming ===")
    for chunk in chain.stream({"style": "two short sentences", "question": "What is a runnable?"}):
        print(chunk, end="", flush=True)
    print()


def demo_structured_output():
    class TopicSummary(BaseModel):
        topic: str = Field(description="The main topic")
        bullets: list[str] = Field(description="3 short bullets")
        difficulty: str = Field(description="beginner | intermediate | advanced")

    llm = get_llm()
    structured = llm.with_structured_output(TopicSummary)

    result = structured.invoke("Explain RAG evaluation metrics briefly.")
    print("\n=== Structured output ===")
    print(result.model_dump())


if __name__ == "__main__":
    demo_messages_and_lcel()
    demo_structured_output()
