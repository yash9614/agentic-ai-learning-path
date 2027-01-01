# Support Triage Evaluation

- Date: 2027-01-01 UTC (2027-01-01T21:12:48+00:00)
- Mode: **offline**
- LLM: none (deterministic rules)
- Embeddings: BAAI/bge-small-en-v1.5
- Vector store: postgres
- Tickets: 36 synthetic; retrieval scored on 34 answerable tickets
- Dataset SHA-256: 101f717f58ea70c74ff327572c6bc0202a09136c29cd10ede045d7c55ee5e9c7

| Metric | Result |
|---|---:|
| classification_accuracy | 0.9444 |
| macro_f1 | 0.9293 |
| retrieval_hit_at_1 | 0.8824 |
| retrieval_hit_at_3 | 0.9412 |
| retrieval_mrr_at_3 | 0.9118 |
| initial_retrieval_hit_at_3 | 0.9412 |
| escalation_precision | 0.8182 |
| escalation_recall | 1.0000 |
| key_fact_accuracy | 1.0000 |
| invalid_citations | 0 |
| latency_mean_ms | 17.87 |
| latency_p50_ms | 15.17 |
| latency_p95_ms | 29.12 |

## Spec targets

| Target | Minimum | Actual | Status |
|---|---:|---:|---|
| classification_accuracy | 0.70 | 0.9444 | PASS |
| retrieval_hit_at_3 | 0.60 | 0.9412 | PASS |

Escalation counts: TP=9, FP=2, FN=0, TN=25.

## Confusion matrix (rows = expected, columns = predicted)

| expected / predicted | billing | technical | account | shipping | returns | other |
|---|---:|---:|---:|---:|---:|---:|
| billing | 7 | 0 | 1 | 0 | 0 | 0 |
| technical | 0 | 5 | 0 | 0 | 0 | 1 |
| account | 0 | 0 | 7 | 0 | 0 | 0 |
| shipping | 0 | 0 | 0 | 7 | 0 | 0 |
| returns | 0 | 0 | 0 | 0 | 6 | 0 |
| other | 0 | 0 | 0 | 0 | 0 | 2 |

## Errors

- EV-006: category account (expected billing); escalate=True (expected False)
- EV-012: category other (expected technical); escalate=True (expected False); retrieval miss at 3
- EV-034: retrieval miss at 3
