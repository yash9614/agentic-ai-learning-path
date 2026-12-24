"""Offline test for the LangSmith RAG demo. No keys needed.

    uv run test_offline.py
"""

import os

for k in ("GROQ_API_KEY", "OPENAI_API_KEY", "LANGSMITH_API_KEY"):
    os.environ.pop(k, None)

import rag_eval  # noqa: E402

results = []


def check(name, ok):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name)


def main() -> int:
    check("generator falls back to extractive without keys", rag_eval.generator_kind() == "extractive")
    out = rag_eval.rag("How long do I have to ask for a refund?")
    check(f"refund question retrieves kb-01 and answers '7 days' ({out['doc_ids']})", "kb-01" in out["doc_ids"] and "7 days" in out["answer"])
    out = rag_eval.rag("Do you ship hardware internationally?")
    check("off-topic question retrieves nothing and abstains", out["doc_ids"] == [] and "don't know" in out["answer"])
    scores = []
    for ex in rag_eval.EXAMPLES:
        o = rag_eval.rag(ex["inputs"]["question"])
        scores.append([e(ex["inputs"], o, ex["outputs"])["score"] for e in rag_eval.EVALUATORS])
    check("all evaluators score 1 on the synthetic dataset", all(s == 1 for row in scores for s in row))
    check("dataset is marked synthetic", "Synthetic" in rag_eval.DATA["note"])
    check("nearest-rank P50/P99 of 1..100", rag_eval.percentile(list(range(1, 101)), 50) == 50 and rag_eval.percentile(list(range(1, 101)), 99) == 99)
    check("offline run exits 0", rag_eval.run_offline(repeat=1) == 0)
    print(f"\n{sum(results)}/{len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
