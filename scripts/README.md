# Offline Verification Scripts

Runnable Python scripts that verify the math, retrieval algorithms, evaluation metrics, citation grounding, RBAC filtering, and PII redaction taught in this repo—**100% offline with zero paid API keys**.

## Scripts

| Script | What It Verifies | Command |
|--------|------------------|---------|
| [`verify_rag_concepts.py`](verify_rag_concepts.py) | Cosine/dot/L2 distance identities, recursive chunking, BM25 + RRF hybrid fusion on exact error codes (`ERR-402`), Precision@k / Recall@k / MRR / NDCG@k, deterministic quote verification, pre-retrieval RBAC + document versioning, and PII redaction | `python3 scripts/verify_rag_concepts.py` |
