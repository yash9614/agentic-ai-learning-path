# JPMorgan Interview Snippets

Runnable, NumPy-only versions of the short snippets in the [JPMorgan Applied AI/ML interview set](../../08-projects-and-interview/JPMORGAN-APPLIED-AI-ML-INTERVIEW.md). No API keys and no model downloads.

| Snippet | Question | What it shows |
| --- | --- | --- |
| `train_mlp` | R1-Q1 to R1-Q3 | Mini-batch training loop with manual backpropagation, weighted binary cross-entropy for imbalanced labels, SGD with momentum |
| `cosine_similarity`, `rank_by_similarity` | R1-Q5 | Cosine similarity and ranking documents by similarity (toy vectors; the guide shows the Hugging Face sentence-transformers version) |
| `check_reply` | R2-Q5 | Deterministic output guardrail: blocks refund promises and replies without citations |
| `psi` | R2-Q7 | Population Stability Index for feature drift |

```bash
uv sync --locked
uv run snippets.py
uv run --locked test_offline.py
```

The guide also shows a PyTorch training loop and a sentence-transformers cosine example. Those are syntax-checked only; this folder keeps the runnable checks dependency-light.
