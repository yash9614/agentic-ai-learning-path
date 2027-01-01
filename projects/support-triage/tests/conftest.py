from __future__ import annotations

import hashlib
import re

import numpy as np
import pytest

from triage.config import Settings
from triage.data import load_documents
from triage.reasoning import Reasoner
from triage.service import TriageService
from triage.store import DIM, MemoryStore


class FakeEmbedder:
    """Small deterministic embedder; no model download needed."""

    name = "fake-test-embedder"

    topics = [
        r"duplicate|twice|two identical",
        r"invoice|tax number",
        r"payment|card.*declined",
        r"subscription|membership|lumen plus",
        r"app|crash",
        r"notification",
        r"outage|website.*down",
        r"coupon|promo",
        r"password",
        r"email address",
        r"hack|unauthori|security",
        r"delete my account|erase|privacy",
        r"parcel|delivery|package.*late",
        r"shipping address|delivery address",
        r"missing",
        r"cancel.*order|cancel an order",
        r"return",
        r"refund|money back",
        r"damaged|broken|wrong item",
        r"warranty",
    ]

    def embed(self, texts: list[str]) -> np.ndarray:
        result = []
        for text in texts:
            v = np.zeros(DIM, dtype=np.float32)
            low = text.lower()
            v[0] = 0.4
            for i, pattern in enumerate(self.topics, 1):
                if re.search(pattern, low):
                    v[i] += 2.0
            for word in re.findall(r"[a-z]{4,}", low):
                h = int.from_bytes(hashlib.sha256(word.encode()).digest()[:4], "big")
                v[40 + h % (DIM - 40)] += 0.15
            result.append(v / np.linalg.norm(v))
        return np.asarray(result)


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch):
    import triage.config

    monkeypatch.setattr(triage.config, "load_dotenv", lambda *args, **kwargs: False)
    for name in (
        "GROQ_API_KEY", "LLM_MODE", "GROQ_MODEL", "LANGSMITH_TRACING", "LANGSMITH_TRACING_V2",
        "LANGCHAIN_TRACING", "LANGCHAIN_TRACING_V2", "LANGSMITH_API_KEY", "HITL_DEFAULT",
        "CONFIDENCE_THRESHOLD", "RELEVANCE_THRESHOLD", "DATABASE_URL",
    ):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def settings():
    return Settings(llm_mode="offline")


@pytest.fixture
def memory_store():
    store = MemoryStore(FakeEmbedder())
    store.replace_documents(load_documents())
    return store


@pytest.fixture
def service(memory_store, settings):
    from langgraph.checkpoint.memory import InMemorySaver

    return TriageService(memory_store, Reasoner(settings), settings, InMemorySaver())


@pytest.fixture
def client(service):
    from fastapi.testclient import TestClient

    from triage.api import create_app

    with TestClient(create_app(service)) as c:
        yield c
