"""Configuration from environment variables and the project-local .env file."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DEFAULT_DB = "postgresql://triage:triage@localhost:55432/support"
ALLOWED_MODELS = ("openai/gpt-oss-20b", "openai/gpt-oss-120b")


def _bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    database_url: str = field(default=DEFAULT_DB, repr=False)
    llm_mode: str = "auto"
    groq_api_key: str = field(default="", repr=False)
    groq_model: str = "openai/gpt-oss-20b"
    embedding_cache: str = str(Path.home() / ".cache" / "fastembed")
    confidence_threshold: float = 0.70
    relevance_threshold: float = 0.55
    hitl_default: bool = False
    tracing: bool = False
    langsmith_project: str = "synthetic-support-triage"

    @property
    def resolved_mode(self) -> str:
        if self.llm_mode == "auto":
            return "groq" if self.groq_api_key else "offline"
        return self.llm_mode


def load_settings() -> Settings:
    load_dotenv(ROOT / ".env", override=False)
    mode = os.getenv("LLM_MODE", "auto").strip().lower() or "auto"
    if mode not in {"auto", "offline", "groq"}:
        raise ValueError("LLM_MODE must be auto, offline or groq")
    model = os.getenv("GROQ_MODEL", ALLOWED_MODELS[0]).strip() or ALLOWED_MODELS[0]
    if model not in ALLOWED_MODELS:
        raise ValueError(f"GROQ_MODEL must be one of {', '.join(ALLOWED_MODELS)}")
    key = os.getenv("GROQ_API_KEY", "").strip()
    if mode == "groq" and not key:
        raise ValueError("LLM_MODE=groq requires GROQ_API_KEY")
    cache = os.getenv("EMBEDDING_CACHE", "").strip() or str(Path.home() / ".cache" / "fastembed")
    s = Settings(
        database_url=os.getenv("DATABASE_URL", "").strip() or DEFAULT_DB,
        llm_mode=mode,
        groq_api_key=key,
        groq_model=model,
        embedding_cache=cache,
        confidence_threshold=float(os.getenv("CONFIDENCE_THRESHOLD", "0.70")),
        relevance_threshold=float(os.getenv("RELEVANCE_THRESHOLD", "0.55")),
        hitl_default=_bool("HITL_DEFAULT"),
        tracing=_bool("LANGSMITH_TRACING"),
        langsmith_project=os.getenv("LANGSMITH_PROJECT", "").strip() or "synthetic-support-triage",
    )
    for name in ("confidence_threshold", "relevance_threshold"):
        if not 0 <= getattr(s, name) <= 1:
            raise ValueError(f"{name} must be between 0 and 1")
    if s.tracing and not os.getenv("LANGSMITH_API_KEY"):
        raise ValueError("LANGSMITH_TRACING=true requires LANGSMITH_API_KEY")
    return s
