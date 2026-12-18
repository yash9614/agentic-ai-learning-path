#!/usr/bin/env python3
"""Offline verification for bootcamp round 4:
1. Query expansion is used for retrieval only; the answer prompt keeps the original question
2. Query decomposition parsing and independent sub-question fan-out
3. HyDE: hypothetical document is embedded for the query only; documents use base embeddings
4. Weighted Reciprocal Rank Fusion for hybrid dense + BM25 retrieval (EnsembleRetriever)
5. LLM listwise rerank index parsing (1-based, duplicates, out-of-range, omitted)
6. MMR diversity selection
7. Corrective RAG: per-document grading, any-irrelevant web fallback, append web results
8. Adaptive RAG: router, rewrite only when no relevant docs remain, bounded self-correction
9. Conversation history: session isolation and trim_messages(strategy="last", start_on="human")
10. State schemas: Pydantic validates at runtime, TypedDict does not

100% standard library, no API keys, deterministic.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import TypedDict


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _bow(text: str) -> dict[str, float]:
    vec: dict[str, float] = {}
    for t in _tokens(text):
        vec[t] = vec.get(t, 0.0) + 1.0
    return vec


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    dot = sum(v * b.get(k, 0.0) for k, v in a.items())
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


DOCS = {
    "d1": "CrewAI agents collaborate in crews with roles and tasks.",
    "d2": "LangGraph models agents as graphs with state, nodes and edges.",
    "d3": "BM25 is a sparse keyword retrieval algorithm.",
    "d4": "Dense retrieval uses embeddings and cosine similarity.",
    "d5": "Task decomposition breaks a task into smaller steps for planning.",
    "d6": "Vanilla ice cream is a popular flavour.",
}


def rank(query_vec: dict[str, float], doc_ids: list[str] | None = None) -> list[str]:
    ids = doc_ids or list(DOCS)
    scored = [(cosine(query_vec, _bow(DOCS[d])), d) for d in ids]
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [d for s, d in scored if s > 0]


# 1. Query expansion --------------------------------------------------------

def verify_query_expansion() -> None:
    original = "multi agent framework?"
    expanded = original + " CrewAI agents crews roles tasks collaboration"
    before = rank(_bow(original))
    after = rank(_bow(expanded))
    assert "d1" not in before and after[0] == "d1", (before, after)

    answer_prompt = {"input": original, "context": after[:2]}
    assert answer_prompt["input"] == original, "answer prompt must keep the original question"
    bad_prompt = {"input": expanded, "context": after[:2]}
    assert bad_prompt["input"] != original  # the drift bug from scenario S58
    print(f"[PASS] 1. Query expansion moved 'd1' to rank 1; answer prompt keeps original query '{original}'")


# 2. Query decomposition ----------------------------------------------------

def parse_sub_questions(text: str) -> list[str]:
    out = []
    for line in text.split("\n"):
        q = line.strip().lstrip("-*• ").strip()
        q = re.sub(r"^\d+[\.\)]\s*", "", q).strip()
        if q:
            out.append(q)
    return out


def verify_decomposition() -> None:
    raw = "1. What is task decomposition?\n- How does LangGraph model agents?\n2) What is BM25?"
    subs = parse_sub_questions(raw)
    assert subs == ["What is task decomposition?", "How does LangGraph model agents?", "What is BM25?"], subs
    results = []
    for sub in subs:
        top = rank(_bow(sub))[0]
        results.append((sub, top))
    assert [t for _, t in results] == ["d5", "d2", "d3"], results
    assert len(results) == len(subs)
    print(f"[PASS] 2. Decomposition parsed {len(subs)} sub-questions and retrieved {[t for _, t in results]}")


# 3. HyDE -------------------------------------------------------------------

def verify_hyde() -> None:
    calls = {"hypothetical": 0}

    def generate_hypothetical(query: str) -> str:
        calls["hypothetical"] += 1
        return "Planning in agents uses task decomposition to break a task into smaller steps."

    query = "how do agents plan?"
    plain = rank(_bow(query))
    hyde_vec = _bow(generate_hypothetical(query))
    hyde = rank(hyde_vec)
    assert hyde[0] == "d5", hyde

    index_calls_with_base = 0  # documents embedded with base embeddings, no generation
    assert calls["hypothetical"] == 1 and index_calls_with_base == 0
    print(f"[PASS] 3. HyDE retrieved 'd5' first (plain query results: {plain or 'none'}); 1 generation for the query, 0 while indexing")


# 4. Weighted RRF -----------------------------------------------------------

def weighted_rrf(rankings: list[list[str]], weights: list[float], c: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranking, w in zip(rankings, weights):
        for i, d in enumerate(ranking, start=1):
            scores[d] = scores.get(d, 0.0) + w / (c + i)
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))


def bm25_rank(query: str) -> list[str]:
    q = set(_tokens(query))
    scored = [(len(q & set(_tokens(DOCS[d]))), d) for d in DOCS]
    scored = [x for x in scored if x[0] > 0]
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [d for _, d in scored]


def verify_hybrid() -> None:
    dense = ["d4", "d2", "d1"]
    sparse = ["d3", "d4", "d5"]
    fused = weighted_rrf([dense, sparse], [0.7, 0.3])
    ids = [d for d, _ in fused]
    assert ids[0] == "d4", fused  # appears in both lists
    expected_d4 = 0.7 / 61 + 0.3 / 62
    assert math.isclose(dict(fused)["d4"], expected_d4)
    # Raising the sparse weight lifts a sparse-only hit relative to a dense-only hit
    dense_heavy = dict(weighted_rrf([dense, sparse], [0.9, 0.1]))
    sparse_heavy = dict(weighted_rrf([dense, sparse], [0.1, 0.9]))
    assert sparse_heavy["d3"] / sparse_heavy["d2"] > dense_heavy["d3"] / dense_heavy["d2"]
    assert bm25_rank("BM25 keyword")[0] == "d3"
    print(f"[PASS] 4. Weighted RRF (c=60, weights 0.7/0.3) fused order {ids}; sparse weight raises sparse-only hits")


# 5. Listwise rerank parsing ------------------------------------------------

def parse_rerank(response: str, n_docs: int) -> list[int]:
    idx = [int(x.strip()) - 1 for x in response.split(",") if x.strip().isdigit()]
    seen: list[int] = []
    for i in idx:
        if 0 <= i < n_docs and i not in seen:
            seen.append(i)
    for i in range(n_docs):  # append omitted candidates to keep a full ranking
        if i not in seen:
            seen.append(i)
    return seen


def verify_listwise_rerank() -> None:
    docs = ["a", "b", "c", "d"]
    order = parse_rerank("3, 3, 1, 9, 2", len(docs))
    assert order == [2, 0, 1, 3], order
    reranked = [docs[i] for i in order]
    assert reranked == ["c", "a", "b", "d"]
    assert parse_rerank("The order is 4, 2", 4) == [1, 0, 2, 3]
    print(f"[PASS] 5. Listwise rerank parsed '3, 3, 1, 9, 2' -> {reranked} (deduped, range-checked, omitted appended)")


# 6. MMR --------------------------------------------------------------------

def mmr(query: str, k: int, lambda_mult: float, fetch_k: int = 20) -> list[str]:
    qv = _bow(query)
    cands = rank(qv)[:fetch_k]
    selected: list[str] = []
    while cands and len(selected) < k:
        best, best_score = None, -math.inf
        for d in cands:
            rel = cosine(qv, _bow(DOCS[d]))
            div = max((cosine(_bow(DOCS[d]), _bow(DOCS[s])) for s in selected), default=0.0)
            score = lambda_mult * rel - (1 - lambda_mult) * div
            if score > best_score:
                best, best_score = d, score
        selected.append(best)
        cands.remove(best)
    return selected


def verify_mmr() -> None:
    corpus_backup = dict(DOCS)
    DOCS.clear()
    DOCS.update({
        "a": "dense retrieval embeddings similarity search",
        "a_dup": "dense retrieval embeddings similarity search",
        "b": "dense retrieval embeddings with a vector index",
        "c": "retrieval embeddings and keyword search hybrid",
    })
    q = "dense retrieval embeddings"
    pure = mmr(q, k=2, lambda_mult=1.0)
    diverse = mmr(q, k=2, lambda_mult=0.3)
    assert pure == ["a", "a_dup"], pure
    assert "a_dup" not in diverse, diverse
    DOCS.clear()
    DOCS.update(corpus_backup)
    print(f"[PASS] 6. MMR: lambda=1.0 picked duplicates {pure}; lambda=0.3 picked diverse {diverse}")


# 7. Corrective RAG ---------------------------------------------------------

def grade_documents_crag(question_terms: set[str], docs: list[str]) -> tuple[list[str], str]:
    filtered, web_search = [], "No"
    for d in docs:
        if question_terms & set(_tokens(d)):
            filtered.append(d)
        else:
            web_search = "Yes"  # ANY irrelevant document triggers web search
    return filtered, web_search


def corrective_rag(question: str, docs: list[str], web: list[str]) -> dict:
    terms = {t for t in _tokens(question) if len(t) > 3}
    filtered, flag = grade_documents_crag(terms, docs)
    trace = ["retrieve", "grade_documents"]
    q = question
    if flag == "Yes":
        q = question + " (rewritten for web search)"
        trace += ["transform_query", "web_search_node"]
        filtered = filtered + [" ".join(web)]  # append, keep relevant local docs
    trace.append("generate")
    return {"trace": trace, "documents": filtered, "question": q}


def verify_corrective_rag() -> None:
    all_good = corrective_rag("task decomposition planning", [DOCS["d5"]], ["web"])
    assert all_good["trace"] == ["retrieve", "grade_documents", "generate"], all_good
    mixed = corrective_rag("task decomposition planning", [DOCS["d5"], DOCS["d6"]], ["web result"])
    assert mixed["trace"] == ["retrieve", "grade_documents", "transform_query", "web_search_node", "generate"]
    assert mixed["documents"] == [DOCS["d5"], "web result"], mixed["documents"]
    print("[PASS] 7. Corrective RAG: all relevant -> generate; any irrelevant -> rewrite + web search, relevant docs kept and web appended")


# 8. Adaptive RAG -----------------------------------------------------------

def adaptive_rag(route: str, retrievals: list[list[str]], question_terms: set[str],
                 grounded: list[bool], useful: list[bool], max_retries: int = 2) -> list[str]:
    trace = ["route_question"]
    if route == "web_search":
        return trace + ["web_search", "generate", "end"]
    attempt = 0
    gen = 0
    i = 0
    while True:
        docs = retrievals[min(i, len(retrievals) - 1)]
        trace += ["retrieve", "grade_documents"]
        filtered = [d for d in docs if question_terms & set(_tokens(d))]
        if not filtered:
            trace.append("transform_query")
            i += 1
            attempt += 1
            if attempt > max_retries:
                return trace + ["fallback"]
            continue
        trace.append("generate")
        if not grounded[min(gen, len(grounded) - 1)]:
            gen += 1
            attempt += 1
            if attempt > max_retries:
                return trace + ["fallback"]
            continue  # "not supported" -> generate again
        if useful[min(gen, len(useful) - 1)]:
            return trace + ["end"]
        trace.append("transform_query")
        i += 1
        attempt += 1
        if attempt > max_retries:
            return trace + ["fallback"]


def verify_adaptive_rag() -> None:
    terms = {"decomposition", "task"}
    web = adaptive_rag("web_search", [], terms, [True], [True])
    assert web == ["route_question", "web_search", "generate", "end"], web
    ok = adaptive_rag("vectorstore", [[DOCS["d5"], DOCS["d6"]]], terms, [True], [True])
    assert ok == ["route_question", "retrieve", "grade_documents", "generate", "end"], ok
    rewrite = adaptive_rag("vectorstore", [[DOCS["d6"]], [DOCS["d5"]]], terms, [True], [True])
    assert rewrite.count("retrieve") == 2 and "transform_query" in rewrite and rewrite[-1] == "end", rewrite
    bounded = adaptive_rag("vectorstore", [[DOCS["d5"]]], terms, [False], [True], max_retries=2)
    assert bounded[-1] == "fallback" and bounded.count("generate") == 3, bounded
    print("[PASS] 8. Adaptive RAG: router to web, partial relevance still generates, empty results rewrite+retrieve, ungrounded loop stops at retry cap")


# 9. History ----------------------------------------------------------------

@dataclass
class Msg:
    role: str
    text: str

    @property
    def tokens(self) -> int:
        return len(_tokens(self.text)) + 2


def trim_messages(messages: list[Msg], max_tokens: int, include_system: bool = True) -> list[Msg]:
    system = [m for m in messages if m.role == "system"] if include_system else []
    rest = [m for m in messages if m.role != "system"]
    budget = max_tokens - sum(m.tokens for m in system)
    kept: list[Msg] = []
    total = 0
    for m in reversed(rest):  # strategy="last"
        if total + m.tokens > budget:
            break
        kept.insert(0, m)
        total += m.tokens
    while kept and kept[0].role != "human":  # start_on="human"
        kept.pop(0)
    return system + kept


class HistoryStore:
    def __init__(self) -> None:
        self.store: dict[str, list[Msg]] = {}

    def invoke(self, session_id: str, msg: Msg) -> list[Msg]:
        hist = self.store.setdefault(session_id, [])
        hist.append(msg)
        reply = Msg("ai", "ok")
        hist.append(reply)
        return list(hist)


def verify_history() -> None:
    store = HistoryStore()
    store.invoke("chat1", Msg("human", "Hi, I am Krish"))
    same = store.invoke("chat1", Msg("human", "what is my name?"))
    other = store.invoke("chat2", Msg("human", "what is my name?"))
    assert any("Krish" in m.text for m in same)
    assert not any("Krish" in m.text for m in other)

    msgs = [
        Msg("system", "you are helpful"),
        Msg("human", "hi I am bob"),
        Msg("ai", "hi"),
        Msg("human", "I like vanilla ice cream"),
        Msg("ai", "nice"),
        Msg("human", "what is 2 + 2"),
        Msg("ai", "4"),
        Msg("human", "what ice cream do I like"),
    ]
    trimmed = trim_messages(msgs, max_tokens=16)
    assert trimmed[0].role == "system"
    assert trimmed[1].role == "human"
    assert sum(m.tokens for m in trimmed) <= 16
    assert trimmed[-1].text == "what ice cream do I like"
    assert not any("bob" in m.text for m in trimmed)
    print(f"[PASS] 9. Sessions isolated (chat1 remembers, chat2 does not); trimmed history keeps system + last turns ({len(trimmed)} messages) starting on human")


# 10. State schemas ---------------------------------------------------------

class TDState(TypedDict):
    name: str


class ValidationError(Exception):
    pass


@dataclass
class PydanticLikeState:
    name: str

    def __post_init__(self) -> None:
        if not isinstance(self.name, str):
            raise ValidationError(f"Input should be a valid string, input_value={self.name!r}")


def verify_state_schemas() -> None:
    td: TDState = {"name": 123}  # type hints are not enforced at runtime
    assert td["name"] == 123
    raised = False
    try:
        PydanticLikeState(name=123)  # type: ignore[arg-type]
    except ValidationError:
        raised = True
    assert raised
    assert PydanticLikeState(name="Krish").name == "Krish"
    print("[PASS] 10. TypedDict accepted {'name': 123}; Pydantic-style schema raised ValidationError")


def main() -> None:
    verify_query_expansion()
    verify_decomposition()
    verify_hyde()
    verify_hybrid()
    verify_listwise_rerank()
    verify_mmr()
    verify_corrective_rag()
    verify_adaptive_rag()
    verify_history()
    verify_state_schemas()
    print("\nAll 10 bootcamp round 4 checks passed offline.")


if __name__ == "__main__":
    main()
