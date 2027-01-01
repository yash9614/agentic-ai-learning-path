"""Evaluate the triage graph on the held-out synthetic ticket set.

Examples:
  uv run --locked python eval.py --mode offline
  uv run --locked python eval.py --mode offline --store memory
  uv run --locked python eval.py --mode groq
  uv run --locked python eval.py --mode offline --langsmith
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from langgraph.checkpoint.memory import InMemorySaver
from langsmith import tracing_context

from triage.config import DATA, ROOT, load_settings
from triage.data import load_documents, load_eval
from triage.graph import build_graph, initial_state
from triage.reasoning import Reasoner
from triage.store import FastEmbedder, MemoryStore, PostgresStore, clean_text

CATEGORIES = ["billing", "technical", "account", "shipping", "returns", "other"]
TARGETS = {"classification_accuracy": 0.70, "retrieval_hit_at_3": 0.60}


def ratio(n: float, d: float) -> float | None:
    return round(n / d, 4) if d else None


def percentile(values: list[float], p: float) -> float:
    ordered = sorted(values)
    index = max(0, math.ceil(p * len(ordered)) - 1)
    return round(ordered[index], 2)


def rank_of(relevant: list[str], retrieved: list[str]) -> int | None:
    for i, doc_id in enumerate(retrieved, 1):
        if doc_id in relevant:
            return i
    return None


def compute_metrics(rows: list[dict]) -> dict[str, Any]:
    if not rows:
        raise ValueError("Evaluation set is empty")
    n = len(rows)
    confusion = {a: {p: 0 for p in CATEGORIES} for a in CATEGORIES}
    for r in rows:
        confusion[r["expected_category"]][r["category"]] += 1

    per_class = {}
    for c in CATEGORIES:
        tp = confusion[c][c]
        fp = sum(confusion[a][c] for a in CATEGORIES if a != c)
        fn = sum(confusion[c][p] for p in CATEGORIES if p != c)
        support = sum(confusion[c].values())
        f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
        per_class[c] = {
            "precision": ratio(tp, tp + fp) or 0.0,
            "recall": ratio(tp, tp + fn) or 0.0,
            "f1": round(f1, 4),
            "support": support,
        }
    present = [c for c in CATEGORIES if per_class[c]["support"] or
               any(confusion[a][c] for a in CATEGORIES)]
    macro_f1 = sum(per_class[c]["f1"] for c in present) / len(present)

    retrieval = [r for r in rows if r["relevant_docs"]]
    ranks = [rank_of(r["relevant_docs"], r["retrieved"]) for r in retrieval]
    initial = [rank_of(r["relevant_docs"], r["initial_retrieved"]) for r in retrieval]

    tp = sum(r["expected_escalate"] and r["escalate"] for r in rows)
    fp = sum(not r["expected_escalate"] and r["escalate"] for r in rows)
    fn = sum(r["expected_escalate"] and not r["escalate"] for r in rows)
    tn = n - tp - fp - fn

    facts = [r for r in rows if r["expected_key_facts"]]
    fact_hits = sum(
        all(f.lower() in r["suggestion"].lower() for f in r["expected_key_facts"]) for r in facts
    )
    latency = [r["latency_ms"] for r in rows]
    invalid_citations = sum(
        1 for r in rows for c in r["citations"] if c not in [*r["retrieved"], *r["past_tickets"]]
    )
    metrics = {
        "classification_accuracy": ratio(sum(r["category"] == r["expected_category"] for r in rows), n),
        "macro_f1": round(macro_f1, 4),
        "retrieval_hit_at_1": ratio(sum(k is not None and k <= 1 for k in ranks), len(ranks)),
        "retrieval_hit_at_3": ratio(sum(k is not None and k <= 3 for k in ranks), len(ranks)),
        "retrieval_mrr_at_3": ratio(sum(1 / k for k in ranks if k is not None and k <= 3), len(ranks)),
        "initial_retrieval_hit_at_3": ratio(sum(k is not None and k <= 3 for k in initial), len(initial)),
        "escalation_precision": ratio(tp, tp + fp),
        "escalation_recall": ratio(tp, tp + fn),
        "key_fact_accuracy": ratio(fact_hits, len(facts)),
        "invalid_citations": invalid_citations,
        "latency_mean_ms": round(sum(latency) / n, 2),
        "latency_p50_ms": percentile(latency, 0.50),
        "latency_p95_ms": percentile(latency, 0.95),
    }
    return {
        "count": n,
        "retrieval_count": len(retrieval),
        "key_fact_count": len(facts),
        "metrics": metrics,
        "escalation_confusion": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
        "per_class": per_class,
        "confusion": confusion,
    }


def check_held_out(tickets: list[dict]) -> None:
    """Reject evaluation tickets that duplicate knowledge-base or past-ticket text."""
    corpus = [clean_text(d.content).lower() for d in load_documents()]
    seen: set[str] = set()
    for t in tickets:
        text = clean_text(t["text"]).lower()
        if t["id"] in seen:
            raise ValueError(f"Duplicate evaluation ID: {t['id']}")
        seen.add(t["id"])
        if any(text in c for c in corpus):
            raise ValueError(f"Evaluation ticket {t['id']} appears in the ingested corpus")


class Recorder:
    """Record the first retrieval so initial and corrected retrieval can be compared."""

    def __init__(self, store):
        self.store = store
        self.initial: list[str] | None = None

    def search(self, query: str, kind: str, **kwargs):
        result = self.store.search(query, kind, **kwargs)
        if kind == "policy" and self.initial is None:
            self.initial = [d["id"] for d in result]
        return result


class Evaluator:
    def __init__(self, store, reasoner: Reasoner, settings):
        self.recorder = Recorder(store)
        self.reasoner = reasoner
        self.settings = settings
        self.graph = build_graph(self.recorder, reasoner, settings, checkpointer=InMemorySaver())

    def run_ticket(self, thread_id: str, text: str) -> dict:
        self.recorder.initial = None
        started = time.perf_counter()
        state = initial_state(
            thread_id, {"text": text, "synthetic": True}, hitl=False, reasoner=self.reasoner
        )
        result = self.graph.invoke(
            state,
            {
                "configurable": {"thread_id": thread_id},
                "run_name": "support_triage_eval",
                "tags": ["support-triage", "synthetic", "eval"],
            },
        )
        elapsed = (time.perf_counter() - started) * 1000
        self.graph.checkpointer.delete_thread(thread_id)
        return {
            "category": result["category"],
            "confidence": result["confidence"],
            "retrieved": [d["id"] for d in result["docs"]],
            "initial_retrieved": self.recorder.initial or [],
            "past_tickets": [d["id"] for d in result["past_tickets"]],
            "citations": [c["id"] for c in result["citations"]],
            "escalate": result["needs_human"],
            "escalation_reasons": result["escalation_reasons"],
            "suggestion": result["suggestion"],
            "mode": result["mode"],
            "retrieval_attempts": result["retrieval_attempts"],
            "latency_ms": round(elapsed, 2),
        }


def show(value: Any) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.4f}" if value <= 1 else f"{value:.2f}"
    return str(value)


def markdown(report: dict) -> str:
    s = report["summary"]
    m = s["metrics"]
    lines = [
        "# Support Triage Evaluation",
        "",
        f"- Date: {report['date']} UTC ({report['timestamp']})",
        f"- Mode: **{report['mode']}**",
        f"- LLM: {report['model'] or 'none (deterministic rules)'}",
        f"- Embeddings: {report['embedding_model']}",
        f"- Vector store: {report['store']}",
        f"- Tickets: {s['count']} synthetic; retrieval scored on {s['retrieval_count']} answerable tickets",
        f"- Dataset SHA-256: {report['dataset_sha256']}",
        "",
        "| Metric | Result |",
        "|---|---:|",
    ]
    lines += [f"| {name} | {show(value)} |" for name, value in m.items()]
    lines += ["", "## Spec targets", "", "| Target | Minimum | Actual | Status |", "|---|---:|---:|---|"]
    for name, target in TARGETS.items():
        value = m[name]
        status = "PASS" if value is not None and value >= target else "FAIL"
        lines.append(f"| {name} | {target:.2f} | {show(value)} | {status} |")
    e = s["escalation_confusion"]
    lines += [
        "",
        f"Escalation counts: TP={e['tp']}, FP={e['fp']}, FN={e['fn']}, TN={e['tn']}.",
        "",
        "## Confusion matrix (rows = expected, columns = predicted)",
        "",
        "| expected / predicted | " + " | ".join(CATEGORIES) + " |",
        "|---|" + "---:|" * len(CATEGORIES),
    ]
    for c in CATEGORIES:
        lines.append(f"| {c} | " + " | ".join(str(s["confusion"][c][p]) for p in CATEGORIES) + " |")
    errors = []
    for r in report["rows"]:
        problems = []
        if r["category"] != r["expected_category"]:
            problems.append(f"category {r['category']} (expected {r['expected_category']})")
        if r["escalate"] != r["expected_escalate"]:
            problems.append(f"escalate={r['escalate']} (expected {r['expected_escalate']})")
        if r["relevant_docs"] and rank_of(r["relevant_docs"], r["retrieved"][:3]) is None:
            problems.append("retrieval miss at 3")
        if problems:
            errors.append(f"- {r['id']}: " + "; ".join(problems))
    lines += ["", "## Errors", "", *(errors or ["None."]), ""]
    return "\n".join(lines)


def _langsmith_accuracy(outputs: dict, reference_outputs: dict) -> dict:
    return {"key": "classification_correct", "score": int(outputs["category"] == reference_outputs["category"])}


def _langsmith_hit(outputs: dict, reference_outputs: dict) -> dict:
    relevant = reference_outputs["relevant_docs"]
    if not relevant:
        score = int(not outputs["citations"])
    else:
        score = int(rank_of(relevant, outputs["retrieved"][:3]) is not None)
    return {"key": "retrieval_hit_at_3", "score": score}


def _langsmith_escalation(outputs: dict, reference_outputs: dict) -> dict:
    return {"key": "escalation_correct", "score": int(outputs["escalate"] == reference_outputs["escalate"])}


def _langsmith_citations(outputs: dict, reference_outputs: dict) -> dict:
    allowed = set(outputs["retrieved"]) | set(outputs["past_tickets"])
    return {"key": "citations_grounded", "score": int(set(outputs["citations"]) <= allowed)}


def run_langsmith(evaluator: Evaluator, dataset_path: Path, mode: str, client=None) -> dict:
    """Upload only the validated synthetic dataset and run a LangSmith experiment."""
    if client is None:
        if not os.getenv("LANGSMITH_API_KEY"):
            raise ValueError("--langsmith requires LANGSMITH_API_KEY")
        from langsmith import Client

        client = Client()
    tickets = load_eval(dataset_path)  # Raises unless the file is marked synthetic.
    check_held_out(tickets)
    digest = hashlib.sha256(dataset_path.read_bytes()).hexdigest()[:12]
    name = f"synthetic-support-triage-{digest}"
    expected = [
        {
            "inputs": {"id": t["id"], "text": t["text"]},
            "outputs": {
                "category": t["category"],
                "relevant_docs": t["relevant_docs"],
                "escalate": t["escalate"],
            },
        }
        for t in tickets
    ]
    if client.has_dataset(dataset_name=name):
        dataset = client.read_dataset(dataset_name=name)
        existing = {
            e.inputs.get("id"): {"inputs": e.inputs, "outputs": e.outputs}
            for e in client.list_examples(dataset_id=dataset.id)
        }
        wanted = {e["inputs"]["id"]: e for e in expected}
        if any(k not in wanted or existing[k] != wanted[k] for k in existing):
            raise ValueError("Existing LangSmith dataset differs from the local synthetic data")
        examples = [e for e in expected if e["inputs"]["id"] not in existing]
    else:
        dataset = client.create_dataset(
            dataset_name=name, description="Synthetic support tickets only (fictional store Lumen Cart)."
        )
        examples = expected
    if examples:
        client.create_examples(dataset_id=dataset.id, examples=examples)

    lookup = {t["id"]: t["text"] for t in tickets}
    failures: list[str] = []

    def target(inputs: dict) -> dict:
        if inputs.get("id") not in lookup or inputs.get("text") != lookup[inputs["id"]]:
            raise ValueError("Refusing to send a non-dataset ticket to LangSmith")
        output = evaluator.run_ticket(uuid4().hex, inputs["text"])
        if mode == "groq" and output["mode"] != "groq":
            failures.append(inputs["id"])
            raise RuntimeError("Groq fallback occurred during LangSmith evaluation")
        return output

    with tracing_context(enabled=True):
        results = client.evaluate(
            target,
            data=name,
            evaluators=[
                _langsmith_accuracy, _langsmith_hit, _langsmith_escalation, _langsmith_citations
            ],
            experiment_prefix=f"support-triage-{mode}",
            metadata={"mode": mode, "synthetic": True, "dataset_sha256": digest},
            max_concurrency=1,
        )
        rows = list(results)
    failed_runs = [r for r in rows if isinstance(r, dict) and getattr(r.get("run"), "error", None)]
    if failures or failed_runs:
        raise RuntimeError("LangSmith experiment contained failed runs")
    return {"dataset": name, "experiment": getattr(results, "experiment_name", None)}


def settings_for(mode: str):
    if mode == "auto":
        return load_settings()
    previous = os.environ.get("LLM_MODE")
    os.environ["LLM_MODE"] = mode
    try:
        return load_settings()
    finally:
        if previous is None:
            os.environ.pop("LLM_MODE", None)
        else:
            os.environ["LLM_MODE"] = previous


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mode", choices=["auto", "offline", "groq"], default="auto")
    parser.add_argument("--store", choices=["postgres", "memory"], default="postgres")
    parser.add_argument("--dataset", type=Path, default=DATA / "eval_tickets.json")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    parser.add_argument("--langsmith", action="store_true", help="Also create a LangSmith experiment")
    parser.add_argument("--fail-under-target", action="store_true",
                        help="Exit with code 1 unless one of the spec targets is met")
    args = parser.parse_args(argv)

    try:
        settings = settings_for(args.mode)
        mode = settings.resolved_mode
        tickets = load_eval(args.dataset)
        check_held_out(tickets)
        if args.langsmith and not os.getenv("LANGSMITH_API_KEY"):
            raise ValueError("--langsmith requires LANGSMITH_API_KEY")
    except ValueError as exc:
        parser.error(str(exc))

    embedder = FastEmbedder(settings.embedding_cache)
    if args.store == "memory":
        store = MemoryStore(embedder)
    else:
        store = PostgresStore(settings.database_url, embedder)
    try:
        if args.store == "memory":
            store.replace_documents(load_documents())
        else:
            store.setup()
            if not store.health()["knowledge_documents"]:
                raise SystemExit("Knowledge base is empty. Run: uv run --locked python ingest.py")
        # Exclude model loading from latency measurements.
        embedder.embed(["warm up"])
        evaluator = Evaluator(store, Reasoner(settings), settings)
        rows = []
        with tracing_context(enabled=False):
            for t in tickets:
                out = evaluator.run_ticket(t["id"], t["text"])
                rows.append({
                    "id": t["id"],
                    "expected_category": t["category"],
                    "relevant_docs": t["relevant_docs"],
                    "expected_escalate": t["escalate"],
                    "expected_key_facts": t.get("expected_key_facts", []),
                    **out,
                })
        modes = Counter(r["mode"] for r in rows)
        if mode == "groq" and modes.get("groq", 0) != len(rows):
            print(
                f"Groq evaluation aborted: {len(rows) - modes.get('groq', 0)} tickets fell back "
                "to offline mode. No results were written.",
                file=sys.stderr,
            )
            return 2

        now = datetime.now(timezone.utc)
        report = {
            "date": now.date().isoformat(),
            "timestamp": now.isoformat(timespec="seconds"),
            "mode": mode,
            "model": settings.groq_model if mode == "groq" else None,
            "embedding_model": embedder.name,
            "store": args.store,
            "dataset_sha256": hashlib.sha256(args.dataset.read_bytes()).hexdigest(),
            "thresholds": {
                "confidence": settings.confidence_threshold,
                "relevance": settings.relevance_threshold,
            },
            "summary": compute_metrics(rows),
            "rows": rows,
        }
        if args.langsmith:
            report["langsmith"] = run_langsmith(evaluator, args.dataset, mode)

        args.output_dir.mkdir(parents=True, exist_ok=True)
        stem = f"{mode}-{args.store}"
        text = markdown(report)
        (args.output_dir / (stem + ".json")).write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        (args.output_dir / (stem + ".md")).write_text(text, encoding="utf-8")
        print(text)
        print(f"Wrote {args.output_dir / (stem + '.md')} and {args.output_dir / (stem + '.json')}")

        m = report["summary"]["metrics"]
        met = any(m[k] is not None and m[k] >= v for k, v in TARGETS.items())
        return 1 if args.fail_under_target and not met else 0
    finally:
        store.close()


if __name__ == "__main__":
    raise SystemExit(main())
