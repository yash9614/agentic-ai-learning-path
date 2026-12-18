#!/usr/bin/env python3
"""Offline verification script for RAG fundamentals, hybrid RRF, evaluation metrics,
deterministic citation checks, pre-retrieval RBAC/version filtering, and PII redaction.

Runs 100% offline using only the Python standard library (no paid API keys required).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import date


# ---------------------------------------------------------------------------
# 1. Embeddings & Distance Metrics
# ---------------------------------------------------------------------------

def dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def l2_norm(v: list[float]) -> float:
    return math.sqrt(sum(x * x for x in v))


def normalize(v: list[float]) -> list[float]:
    n = l2_norm(v)
    return [x / n for x in v] if n > 0 else v


def cosine_similarity(a: list[float], b: list[float]) -> float:
    return dot(a, b) / (l2_norm(a) * l2_norm(b))


def l2_distance(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def verify_distance_metrics() -> None:
    q = [1.0, 1.0, 0.0]
    d1 = [2.0, 2.0, 0.0]  # same direction, 2x magnitude
    d2 = [0.0, 0.0, 1.0]  # orthogonal

    assert math.isclose(cosine_similarity(q, d1), 1.0, rel_tol=1e-9)
    assert math.isclose(l2_distance(q, d1), math.sqrt(2.0), rel_tol=1e-9)
    assert math.isclose(cosine_similarity(q, d2), 0.0, abs_tol=1e-9)

    qn, d1n, d2n = normalize(q), normalize(d1), normalize(d2)
    assert math.isclose(dot(qn, d1n), cosine_similarity(q, d1), rel_tol=1e-9)
    # Unit-vector identity: ||q - d||^2 == 2 * (1 - cos(q, d))
    assert math.isclose(l2_distance(qn, d2n) ** 2, 2.0 * (1.0 - cosine_similarity(q, d2)), rel_tol=1e-9)
    print("[PASS] 1. Distance metrics (cosine, dot, L2, unit-vector identity)")


# ---------------------------------------------------------------------------
# 2. Recursive Character Chunking with Overlap
# ---------------------------------------------------------------------------

def recursive_chunk(text: str, chunk_size: int = 120, chunk_overlap: int = 20) -> list[str]:
    """Minimal recursive-style chunker respecting paragraph -> sentence -> word boundaries."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    units: list[str] = []
    for p in paragraphs:
        if len(p) <= chunk_size:
            units.append(p)
        else:
            units.extend(s.strip() for s in re.split(r"(?<=[.!?])\s+", p) if s.strip())

    chunks: list[str] = []
    current = ""
    for unit in units:
        candidate = f"{current} {unit}".strip() if current else unit
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current:
                chunks.append(current)
                tail = current[-chunk_overlap:].strip() if chunk_overlap > 0 else ""
                current = f"{tail} {unit}".strip() if tail and len(f"{tail} {unit}") <= chunk_size else unit
            else:
                chunks.append(unit[:chunk_size])
                current = unit[max(0, chunk_size - chunk_overlap):]
    if current:
        chunks.append(current)
    return chunks


def verify_chunking() -> None:
    sample = (
        "Refunds are processed within 5 to 7 business days after inspection.\n\n"
        "Opened electronics carry a 15% restocking fee unless defective. "
        "Defective items receive a full refund plus prepaid return shipping.\n\n"
        "International orders follow customs clearance rules and may take 14 days."
    )
    chunks = recursive_chunk(sample, chunk_size=120, chunk_overlap=20)
    assert len(chunks) >= 3
    assert all(len(c) <= 120 for c in chunks)
    # Overlap preserves context across adjacent chunks when they fit
    assert any("restocking fee" in c for c in chunks)
    assert any("prepaid return shipping" in c for c in chunks)
    print(f"[PASS] 2. Recursive chunking ({len(chunks)} chunks, max_len={max(len(c) for c in chunks)})")


# ---------------------------------------------------------------------------
# 3. BM25 + Reciprocal Rank Fusion (RRF) on Exact Error Codes
# ---------------------------------------------------------------------------

def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_-]+", text.lower())


def bm25_rank(query: str, docs: dict[str, str], k1: float = 1.5, b: float = 0.75) -> list[str]:
    tokenized = {doc_id: tokenize(text) for doc_id, text in docs.items()}
    N = len(docs)
    avgdl = sum(len(toks) for toks in tokenized.values()) / N
    q_terms = tokenize(query)

    scores: dict[str, float] = {}
    for doc_id, toks in tokenized.items():
        dl = len(toks)
        score = 0.0
        for term in q_terms:
            df = sum(1 for tlist in tokenized.values() if term in tlist)
            if df == 0:
                continue
            idf = math.log((N - df + 0.5) / (df + 0.5) + 1.0)
            tf = toks.count(term)
            score += idf * (tf * (k1 + 1.0)) / (tf + k1 * (1.0 - b + b * dl / avgdl))
        scores[doc_id] = score
    return [doc_id for doc_id, s in sorted(scores.items(), key=lambda x: x[1], reverse=True) if s > 0]


def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranked_list in rankings:
        for rank, doc_id in enumerate(ranked_list, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


def verify_hybrid_rrf() -> None:
    # Exact worked example from PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md
    bm25_order = ["A", "C", "D"]
    dense_order = ["B", "C", "D", "A"]
    fused = dict(rrf_fuse([bm25_order, dense_order], k=60))
    assert math.isclose(fused["A"], 1 / 61 + 1 / 64, rel_tol=1e-9)
    assert math.isclose(fused["B"], 1 / 61, rel_tol=1e-9)
    assert fused["A"] > fused["B"]

    # Exact error-code test (why BM25 is essential alongside dense retrieval)
    corpus = {
        "generic_checkout": "Troubleshooting checkout payment failures and retrying declined cards.",
        "err_402_doc": "Error code ERR-402 indicates 3DS authentication timeout during checkout.",
        "refund_doc": "Refunds take 5 to 7 working days to appear on the original card.",
    }
    bm25_hits = bm25_rank("What does ERR-402 mean?", corpus)
    assert bm25_hits[0] == "err_402_doc"
    print(f"[PASS] 3. BM25 + RRF hybrid fusion (RRF(A)={fused['A']:.5f} > RRF(B)={fused['B']:.5f}; ERR-402 top-1)")


# ---------------------------------------------------------------------------
# 4. RAG Retrieval Evaluation Metrics (Precision@k, Recall@k, MRR, NDCG@k)
# ---------------------------------------------------------------------------

def precision_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    top_k = retrieved[:k]
    return sum(1 for d in top_k if d in relevant) / k


def recall_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    top_k = retrieved[:k]
    return sum(1 for d in top_k if d in relevant) / len(relevant)


def reciprocal_rank(retrieved: list[str], relevant: set[str]) -> float:
    for rank, d in enumerate(retrieved, start=1):
        if d in relevant:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    dcg = sum((1.0 / math.log2(i + 1)) for i, d in enumerate(retrieved[:k], start=1) if d in relevant)
    ideal_hits = min(len(relevant), k)
    idcg = sum((1.0 / math.log2(i + 1)) for i in range(1, ideal_hits + 1))
    return dcg / idcg if idcg > 0 else 0.0


def verify_retrieval_metrics() -> None:
    retrieved = ["d1", "d2", "d3", "d5"]
    relevant = {"d2", "d5"}
    p4 = precision_at_k(retrieved, relevant, 4)
    r4 = recall_at_k(retrieved, relevant, 4)
    rr = reciprocal_rank(retrieved, relevant)
    n4 = ndcg_at_k(retrieved, relevant, 4)

    assert math.isclose(p4, 0.500, rel_tol=1e-9)
    assert math.isclose(r4, 1.000, rel_tol=1e-9)
    assert math.isclose(rr, 0.500, rel_tol=1e-9)
    assert math.isclose(n4, 0.6509209298071325, rel_tol=1e-6)
    print(f"[PASS] 4. Retrieval metrics (P@4={p4:.3f}, R@4={r4:.3f}, RR={rr:.3f}, NDCG@4={n4:.4f})")


# ---------------------------------------------------------------------------
# 5. Deterministic Citation Quote Verification
# ---------------------------------------------------------------------------

def flatten(text: str) -> str:
    return " ".join(text.split()).lower()


def verify_quote_grounding() -> None:
    chunk = "Refunds are processed in   5 to 7 working days\nafter warehouse inspection."
    good_quote = "Refunds are processed in 5 to 7 working days after warehouse inspection."
    hallucinated_quote = "Refunds are processed within 24 hours automatically."

    assert flatten(good_quote) in flatten(chunk)
    assert flatten(hallucinated_quote) not in flatten(chunk)
    print("[PASS] 5. Deterministic citation quote verification (catches hallucinated quotes)")


# ---------------------------------------------------------------------------
# 6. Pre-Retrieval RBAC + Document Versioning & Freshness
# ---------------------------------------------------------------------------

@dataclass
class User:
    username: str
    department: str
    is_employee: bool


@dataclass
class Doc:
    doc_id: str
    title: str
    department: str
    visibility: str  # "public" | "internal" | "restricted"
    version: int
    status: str      # "active" | "superseded"
    updated_on: date


def readable_docs(docs: list[Doc], user: User, include_history: bool = False) -> list[Doc]:
    allowed = []
    for d in docs:
        vis_ok = (
            d.visibility == "public"
            or (d.visibility == "internal" and user.is_employee)
            or (d.visibility == "restricted" and d.department == user.department)
        )
        ver_ok = d.status == "active" or include_history
        if vis_ok and ver_ok:
            allowed.append(d)
    return allowed


def verify_enterprise_rbac_and_versioning() -> None:
    docs = [
        Doc("refund", "Refund Policy", "support", "public", 1, "active", date(2026, 9, 1)),
        Doc("travel_v2", "Travel Policy", "finance", "internal", 2, "superseded", date(2025, 1, 10)),
        Doc("travel_v3", "Travel Policy", "finance", "internal", 3, "active", date(2026, 8, 15)),
        Doc("comp_hr", "Compensation Bands", "hr", "restricted", 1, "active", date(2026, 9, 20)),
    ]
    guest = User("guest", "none", False)
    alice = User("alice", "engineering", True)
    bob = User("bob", "hr", True)

    assert [d.doc_id for d in readable_docs(docs, guest)] == ["refund"]
    assert [d.doc_id for d in readable_docs(docs, alice)] == ["refund", "travel_v3"]
    assert [d.doc_id for d in readable_docs(docs, alice, include_history=True)] == [
        "refund", "travel_v2", "travel_v3"
    ]
    assert [d.doc_id for d in readable_docs(docs, bob)] == ["refund", "travel_v3", "comp_hr"]
    print("[PASS] 6. Pre-retrieval RBAC & document version filtering (guest/alice/bob + history)")


# ---------------------------------------------------------------------------
# 7. PII Redaction Before Embedding / Audit Logging
# ---------------------------------------------------------------------------

PII_PATTERNS = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[EMAIL]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[SSN]"),
    (re.compile(r"\b(?:sk|gsk|hf)_[A-Za-z0-9_-]{8,}\b|\bsk-[A-Za-z0-9_-]{8,}\b"), "[SECRET]"),
]


def redact_pii(text: str) -> str:
    out = text
    for pattern, token in PII_PATTERNS:
        out = pattern.sub(token, out)
    return out


def verify_pii_redaction() -> None:
    raw = "Contact alice@company.com with SSN 123-45-6789 and key gsk_example123456."
    cleaned = redact_pii(raw)
    assert "alice@company.com" not in cleaned
    assert "123-45-6789" not in cleaned
    assert "gsk_example123456" not in cleaned
    assert "[EMAIL]" in cleaned and "[SSN]" in cleaned and "[SECRET]" in cleaned
    print("[PASS] 7. PII & secret redaction before embedding / audit logging")


def main() -> None:
    verify_distance_metrics()
    verify_chunking()
    verify_hybrid_rrf()
    verify_retrieval_metrics()
    verify_quote_grounding()
    verify_enterprise_rbac_and_versioning()
    verify_pii_redaction()
    print("\nAll 7 RAG verification checks passed offline.")


if __name__ == "__main__":
    main()
