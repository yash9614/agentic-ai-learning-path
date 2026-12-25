# Wipro Interview Snippets: Coding Answers

Runnable versions of the coding answers (Q17–Q19) in the [Wipro AI/ML interview set](../../08-projects-and-interview/WIPRO-AI-ML-INTERVIEW.md). Standard library only, no keys.

| Function | Question | Notes |
| --- | --- | --- |
| `second_largest_distinct`, `second_largest_sorted`, `second_largest_with_duplicates` | Q17 | Distinct vs counting duplicates (`[5, 5, 3]`), empty lists, negatives |
| `flatten_recursive`, `flatten_iterative` | Q18 | Strings kept whole; iterative version handles very deep nesting |
| `maximum_builtin`, `maximum_loop` | Q19 | Empty list raises `ValueError`; works with all-negative lists |

```bash
uv sync --locked
uv run coding.py
uv run --locked test_offline.py
```
