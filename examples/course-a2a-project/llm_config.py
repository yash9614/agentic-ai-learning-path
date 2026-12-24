"""Model choice for the course A2A project.

Default: an open-weight model on Groq (GROQ_API_KEY).
Optional: OpenAI (OPENAI_API_KEY) when Groq is not configured.
Offline: if neither key is set, the agents fall back to calling their own tool
directly, so the A2A protocol flow (card discovery, tasks, artifacts) can be
demonstrated and tested without any LLM key.
"""

import os

from dotenv import load_dotenv

load_dotenv()


def provider() -> str:
    if os.getenv("GROQ_API_KEY"):
        return "groq"
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    return "offline"


def langchain_llm():
    if provider() == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"), temperature=0)
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)


def crewai_llm() -> str:
    if provider() == "groq":
        return "groq/" + os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    return os.getenv("OPENAI_MODEL", "gpt-4o-mini")
