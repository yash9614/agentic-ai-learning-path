# Offline Verification Scripts

Runnable Python scripts that verify the math, retrieval algorithms, evaluation metrics, citation grounding, RBAC filtering, advanced RAG paradigms, guardrails, and LLM gateway patterns taught in this repo—**100% offline with zero paid API keys**.

## Scripts

| Script | What It Verifies | Command |
|--------|------------------|---------|
| [`verify_rag_concepts.py`](verify_rag_concepts.py) | Cosine/dot/L2 distance identities, recursive chunking, BM25 + RRF hybrid fusion on exact error codes (`ERR-402`), Precision@k / Recall@k / MRR / NDCG@k, deterministic quote verification, pre-retrieval RBAC + document versioning, and PII redaction | `python3 scripts/verify_rag_concepts.py` |
| [`verify_advanced_rag_patterns.py`](verify_advanced_rag_patterns.py) | PageIndex vectorless tree traversal, CAG latency math + RBAC/TTL semantic cache, GraphRAG 2-hop traversal, bounded iterative self-reflection loop, deterministic input guardrails, and LLM Gateway complexity routing + fallback chain | `python3 scripts/verify_advanced_rag_patterns.py` |
| [`verify_bootcamp_round3.py`](verify_bootcamp_round3.py) | Evaluation heuristics (concision, correctness, groundedness), semantic chunking by sentence-similarity drop, score-threshold + metadata-filtered retrieval, HITL breakpoint/update_state/time travel, orchestrator-worker `Send` + reducer, evaluator-optimizer cap, gateway cost & cache hit-rate | `python3 scripts/verify_bootcamp_round3.py` |
| [`verify_bootcamp_round4.py`](verify_bootcamp_round4.py) | Query expansion keeps the original question, decomposition parsing and fan-out, HyDE query-only embedding, weighted RRF hybrid fusion, listwise rerank index parsing, MMR diversity selection, Corrective RAG grading/web-fallback, Adaptive RAG routing + bounded self-correction, history trimming and session isolation, Pydantic vs TypedDict state validation | `python3 scripts/verify_bootcamp_round4.py` |
| [`verify_mcp_a2a_security_and_approvals.py`](verify_mcp_a2a_security_and_approvals.py) | MCP per-URI subscriptions and URI-only update hints, A2A hashed API-key authentication with public Agent Card and 401 outcomes, per-skill scopes with task `REJECTED`, prefix skill-detection pitfall, deterministic refund rules + ownership, LLM recommendation vs verified data, approval state check (409) + re-validation + double-approval protection, unfinished flow → `FAILED`/502 | `python3 scripts/verify_mcp_a2a_security_and_approvals.py` |
