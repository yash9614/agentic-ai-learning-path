#!/usr/bin/env python3
"""Offline verification for bootcamp round 3:
1. LangSmith-style evaluators: heuristic concision + deterministic keyword groundedness/correctness
2. Semantic chunking by consecutive-sentence cosine drop
3. Score-threshold + metadata-filtered retrieval
4. HITL checkpoints: interrupt_before simulation, update_state edit, time-travel replay
5. Orchestrator-worker Send fan-out with operator.add reducer
6. Evaluator-optimizer loop with iteration cap
7. Gateway cost accounting and response cache hit-rate

100% standard library, no API keys, deterministic.
"""

from __future__ import annotations

import math
import operator
import re
from dataclasses import dataclass, field


def _tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) > 2}


# ---------------------------------------------------------------------------
# 1. Evaluators
# ---------------------------------------------------------------------------

def concision(outputs: dict, reference_outputs: dict) -> bool:
    return len(outputs["response"]) < 2 * len(reference_outputs["answer"])


def keyword_correctness(response: str, reference: str, min_overlap: float = 0.5) -> bool:
    ref = _tokens(reference)
    return len(_tokens(response) & ref) / len(ref) >= min_overlap if ref else False


def keyword_groundedness(response: str, docs: list[str], max_unsupported: float = 0.34) -> bool:
    resp = _tokens(response)
    supported = set().union(*(_tokens(d) for d in docs)) if docs else set()
    unsupported = resp - supported
    return len(unsupported) / len(resp) <= max_unsupported if resp else False


def verify_evaluators() -> None:
    ref = {"answer": "A framework for building LLM applications"}
    assert concision({"response": "A framework for LLM apps"}, ref)
    assert not concision({"response": "Well, " + "a very long rambling explanation " * 5}, ref)
    assert keyword_correctness("LangChain is a framework for building LLM applications", ref["answer"])
    assert not keyword_correctness("It is a database.", ref["answer"])
    docs = ["ReAct integrates reasoning and acting, interleaving thoughts and actions."]
    assert keyword_groundedness("ReAct interleaves reasoning and actions.", docs)
    assert not keyword_groundedness("ReAct was invented on Mars by quantum robots.", docs)

    dataset = [
        ({"response": "LangChain is a framework for building LLM applications"}, ref, True),
        ({"response": "It is a database."}, ref, False),
    ]
    passed = sum(keyword_correctness(o["response"], r["answer"]) == expected for o, r, expected in dataset)
    assert passed == len(dataset)
    print("[PASS] 1. Evaluators (concision heuristic, correctness, groundedness on a 2-example dataset)")


# ---------------------------------------------------------------------------
# 2. Semantic chunking
# ---------------------------------------------------------------------------

def bow(sentence: str, vocab: list[str]) -> list[float]:
    toks = re.findall(r"[a-z]+", sentence.lower())
    return [float(toks.count(v)) for v in vocab]


def cosine(a: list[float], b: list[float]) -> float:
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


def semantic_chunk(sentences: list[str], threshold: float = 0.3) -> list[list[str]]:
    vocab = sorted({t for s in sentences for t in re.findall(r"[a-z]+", s.lower())})
    vecs = [bow(s, vocab) for s in sentences]
    chunks, current = [], [sentences[0]]
    for i in range(len(sentences) - 1):
        if cosine(vecs[i], vecs[i + 1]) < threshold:
            chunks.append(current)
            current = []
        current.append(sentences[i + 1])
    chunks.append(current)
    return chunks


def verify_semantic_chunking() -> None:
    sentences = [
        "LangChain is a framework for building applications with LLMs.",
        "LangChain provides modular abstractions to combine LLMs with tools.",
        "LangChain lets you build chains and agents that combine LLMs with tools.",
        "The Eiffel Tower is located in Paris.",
        "Paris is the capital of France and a popular tourist destination.",
    ]
    chunks = semantic_chunk(sentences, threshold=0.2)
    assert len(chunks) == 2, chunks
    assert len(chunks[0]) == 3 and len(chunks[1]) == 2
    print(f"[PASS] 2. Semantic chunking split at the topic change ({[len(c) for c in chunks]} sentences per chunk)")


# ---------------------------------------------------------------------------
# 3. Score threshold + metadata filter
# ---------------------------------------------------------------------------

@dataclass
class Doc:
    text: str
    source: str
    vec: list[float]


def retrieve(query_vec, docs, k=2, threshold=None, source=None):
    scored = [(cosine(query_vec, d.vec), d) for d in docs if source is None or d.source == source]
    scored.sort(key=lambda x: x[0], reverse=True)
    if threshold is not None:
        scored = [s for s in scored if s[0] >= threshold]
    return [d for _, d in scored[:k]]


def verify_threshold_filter() -> None:
    docs = [
        Doc("pancakes for breakfast", "tweet", [0.1, 0.9]),
        Doc("weather forecast cloudy", "news", [0.95, 0.05]),
        Doc("weather app launch", "tweet", [0.8, 0.2]),
        Doc("stolen bike report", "news", [0.0, 1.0]),
    ]
    q = [1.0, 0.0]  # "weather"
    assert [d.source for d in retrieve(q, docs, k=2)] == ["news", "tweet"]
    only_news = retrieve(q, docs, k=2, source="news")
    assert all(d.source == "news" for d in only_news) and only_news[0].text.startswith("weather forecast")
    strict = retrieve(q, docs, k=5, threshold=0.98)
    assert len(strict) == 1
    none = retrieve([0.0, -1.0], docs, k=5, threshold=0.5)
    assert none == []
    print("[PASS] 3. Retriever modes (metadata filter, score threshold, empty result below threshold)")


# ---------------------------------------------------------------------------
# 4. HITL checkpoints, update_state and time travel
# ---------------------------------------------------------------------------

@dataclass
class Checkpoint:
    step: int
    messages: list[str]
    next_node: str | None
    tool_result: int | None = None


class HitlGraph:
    """Tiny simulation of assistant -> tools with interrupt_before=['tools']."""

    def __init__(self):
        self.history: list[Checkpoint] = []

    def start(self, request: str) -> None:
        a, b = self._parse(request)
        self.history = [Checkpoint(0, [request], "assistant"),
                        Checkpoint(1, [request, f"tool_call multiply({a}, {b})"], "tools")]

    @staticmethod
    def _parse(text: str) -> tuple[int, int]:
        nums = [int(n) for n in re.findall(r"\d+", text)]
        return nums[-2], nums[-1]

    def state(self) -> Checkpoint:
        return self.history[-1]

    def update_state(self, message: str) -> None:
        last = self.state()
        a, b = self._parse(message)
        self.history.append(Checkpoint(last.step + 1, last.messages + [message, f"tool_call multiply({a}, {b})"], "tools"))

    def resume(self) -> Checkpoint:
        last = self.state()
        assert last.next_node == "tools"
        a, b = self._parse(last.messages[-1])
        done = Checkpoint(last.step + 1, last.messages + [f"result {a * b}"], None, a * b)
        self.history.append(done)
        return done

    def replay_from(self, step: int) -> None:
        self.history = [c for c in self.history if c.step <= step]


def verify_hitl_time_travel() -> None:
    g = HitlGraph()
    g.start("Multiply 2 and 3")
    assert g.state().next_node == "tools"           # paused at breakpoint
    g.update_state("No, please multiply 15 and 6")  # human edit
    done = g.resume()
    assert done.tool_result == 90

    g.replay_from(1)                                # time travel back to before tools ran
    assert g.state().next_node == "tools"
    done2 = g.resume()
    assert done2.tool_result == 6                   # original call, since the edit came later
    print("[PASS] 4. HITL breakpoint, update_state edit (15*6=90) and time-travel replay (2*3=6)")


# ---------------------------------------------------------------------------
# 5. Orchestrator-worker with Send + reducer
# ---------------------------------------------------------------------------

def orchestrator_worker(topic: str) -> dict:
    sections = [f"{topic}: intro", f"{topic}: methods", f"{topic}: results"]      # planner
    sends = [{"section": s} for s in sections]                                     # Send fan-out
    writes = [{"completed_sections": [f"draft of {w['section']}"]} for w in sends]  # parallel workers
    completed: list[str] = []
    for w in writes:
        completed = operator.add(completed, w["completed_sections"])              # reducer
    return {"sections": sections, "completed_sections": completed,
            "final_report": "\n".join(completed)}


def verify_orchestrator_worker() -> None:
    out = orchestrator_worker("Agentic AI RAG")
    assert len(out["completed_sections"]) == 3
    assert out["final_report"].count("draft of") == 3
    print("[PASS] 5. Orchestrator-worker: planner -> 3 Send workers -> operator.add reduce -> synthesizer")


# ---------------------------------------------------------------------------
# 6. Evaluator-optimizer with cap
# ---------------------------------------------------------------------------

def evaluator_optimizer(quality_per_round: list[int], target: int = 8, max_rounds: int = 3):
    rounds = 0
    for q in quality_per_round:
        rounds += 1
        if q >= target:
            return rounds, "Accepted"
        if rounds >= max_rounds:
            return rounds, "Stopped at cap"
    return rounds, "Stopped (no more candidates)"


def verify_evaluator_optimizer() -> None:
    assert evaluator_optimizer([4, 6, 9, 10]) == (3, "Accepted")
    assert evaluator_optimizer([1, 2, 3, 4, 5], max_rounds=3) == (3, "Stopped at cap")
    print("[PASS] 6. Evaluator-optimizer accepts on round 3 and stops at the iteration cap")


# ---------------------------------------------------------------------------
# 7. Gateway cost + cache
# ---------------------------------------------------------------------------

PRICES_PER_M = {  # illustrative USD per 1M tokens (input, output)
    "small": (0.05, 0.08),
    "large": (0.59, 0.79),
}


def cost(model: str, in_tok: int, out_tok: int) -> float:
    pin, pout = PRICES_PER_M[model]
    return (in_tok * pin + out_tok * pout) / 1_000_000


def verify_gateway_cost_cache() -> None:
    c_small = cost("small", 1000, 500)
    c_large = cost("large", 1000, 500)
    assert c_large > c_small
    cache: dict[str, str] = {}
    hits = 0
    requests = ["what is rag", "What is RAG?", "what is cag", "what is rag"]
    for r in requests:
        key = " ".join(r.lower().replace("?", "").split())
        if key in cache:
            hits += 1
        else:
            cache[key] = "answer"
    assert hits == 2 and len(cache) == 2
    print(f"[PASS] 7. Gateway cost (large/small = {c_large / c_small:.1f}x) and cache hit-rate {hits}/{len(requests)}")


def main() -> None:
    verify_evaluators()
    verify_semantic_chunking()
    verify_threshold_filter()
    verify_hitl_time_travel()
    verify_orchestrator_worker()
    verify_evaluator_optimizer()
    verify_gateway_cost_cache()
    print("\nAll 7 bootcamp round 3 checks passed offline.")


if __name__ == "__main__":
    main()
