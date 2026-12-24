# RAGAS Evaluation for Agentic RAG (Runnable, Open-Weight Judge)

> How to **run** RAGAS, not just read metric definitions. Verified against **ragas 0.4.4** using the `ragas.metrics.collections` API, with an open-weight judge on Groq and local Hugging Face embeddings. Metric definitions: [reference/RAGAS-METRICS.md](../reference/RAGAS-METRICS.md) · background: [RAGAS from divesh-sse](RAGAS-FROM-DIVESH-SSE.md). Runnable file: [`examples/review-gaps/ragas_eval_groq.py`](../examples/review-gaps/ragas_eval_groq.py).

Related: [LangSmith Evaluation, Vector Stores & Semantic Chunking](LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md) · [Production RAG: Hybrid, Rerank & Eval](PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md) · [LLM Observability](../06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md)

---

## 1. What RAGAS measures

| Metric | Question | Needs reference answer? | Diagnoses |
|--------|----------|-------------------------|-----------|
| **Faithfulness** | Are the answer's claims supported by the retrieved context? | No | Hallucination / grounding |
| **Answer (Response) Relevancy** | Does the answer address the question? | No | Off-topic or incomplete answers |
| **Context Precision** | Are relevant chunks ranked near the top? | Yes (reference) | Retrieval ranking |
| **Context Recall** | Does the retrieved context cover the reference answer? | Yes | Retrieval coverage |

Scores are between 0 and 1, higher is better. Faithfulness and relevancy can run without a golden set; precision and recall need reference answers.

## 2. Setup with an open-weight judge

```bash
pip install ragas openai langchain-huggingface sentence-transformers
export GROQ_API_KEY=...     # never commit keys
```

```python
from openai import AsyncOpenAI
from ragas.embeddings import HuggingFaceEmbeddings
from ragas.llms import llm_factory

client = AsyncOpenAI(base_url="https://api.groq.com/openai/v1", api_key=os.environ["GROQ_API_KEY"])
judge = llm_factory("llama-3.3-70b-versatile", provider="openai", client=client)
embeddings = HuggingFaceEmbeddings(model="BAAI/bge-small-en-v1.5")
```

A judge from a different model family than the generator reduces correlated bias. For fully local evaluation, point the client at a vLLM or Ollama OpenAI-compatible server.

## 3. Scoring single samples (collections API)

```python
from ragas.metrics.collections import AnswerRelevancy, ContextRecall, Faithfulness
from ragas.metrics.collections import ContextPrecisionWithReference as ContextPrecision

faithfulness = Faithfulness(llm=judge)
relevancy = AnswerRelevancy(llm=judge, embeddings=embeddings)
precision = ContextPrecision(llm=judge)
recall = ContextRecall(llm=judge)

f = faithfulness.score(user_input=q, response=answer, retrieved_contexts=contexts).value
r = relevancy.score(user_input=q, response=answer).value
p = precision.score(user_input=q, reference=reference, retrieved_contexts=contexts).value
c = recall.score(user_input=q, retrieved_contexts=contexts, reference=reference).value
```

Each sample needs:

| Field | Meaning |
|-------|---------|
| `user_input` | The question |
| `retrieved_contexts` | List of chunk texts the retriever returned |
| `response` | The generated answer |
| `reference` | Ground-truth answer (for precision/recall/correctness) |

Use `.ascore(...)` in async code. Older tutorials use `evaluate(dataset, metrics=[...])` with `SingleTurnSample` objects and wrapper classes such as `LangchainLLMWrapper`; RAGAS 0.4 keeps `evaluate()` but the collections metrics above are the current per-sample API.

## 4. Batch evaluation

Loop over the dataset and score each sample with the collections metrics, then average. This keeps one API for single and batch use:

```python
def evaluate_dataset(samples):
    rows = []
    for s in samples:
        rows.append({
            "faithfulness": faithfulness.score(user_input=s["user_input"], response=s["response"],
                                               retrieved_contexts=s["retrieved_contexts"]).value,
            "context_recall": recall.score(user_input=s["user_input"], retrieved_contexts=s["retrieved_contexts"],
                                           reference=s["reference"]).value,
        })
    return {k: sum(r[k] for r in rows) / len(rows) for k in rows[0]}
```

RAGAS also has `evaluate(dataset=EvaluationDataset.from_list(samples), metrics=[...])`. In ragas 0.4 the metric classes imported from `ragas.metrics` (for example `LLMContextRecall`, `ResponseRelevancy`) emit a deprecation warning pointing to `ragas.metrics.collections`, so prefer the collections API for new code.

## 5. How RAGAS fits with LangSmith

```text
LangSmith tracing    -> what happened in each run (retrieved chunks, prompt, tokens, latency)
LangSmith datasets   -> store questions + reference answers; compare experiments over versions
LangSmith evaluators -> custom code or LLM-as-judge scores attached to experiments
RAGAS                -> standardized RAG metrics you can run anywhere, including offline/CI
```

A practical loop:

1. Build a golden dataset (20–100 questions with reference answers) and keep it in version control or a LangSmith dataset.
2. Run your RAG pipeline and collect `retrieved_contexts` and `response` per question.
3. Score with RAGAS; log the per-sample scores and traces to LangSmith (or Langfuse) for inspection.
4. Use the diagnostic table in [reference/RAGAS-METRICS.md](../reference/RAGAS-METRICS.md): low context recall → retrieval coverage; low faithfulness → grounding.
5. Gate releases on the golden set in CI; track trends, not single runs.

```mermaid
flowchart LR
    G[Golden dataset] --> P[RAG pipeline]
    P --> S[retrieved_contexts + response]
    S --> R[RAGAS metrics]
    R --> D[Per-sample scores]
    D --> L[LangSmith / Langfuse experiments]
    D --> C{Regression?}
    C -->|yes| F[Fix retriever, prompt or model]
    F --> P
```

## 6. Evaluating agents, not just RAG

RAGAS also includes agent metrics such as `ToolCallAccuracy`, `ToolCallF1`, `AgentGoalAccuracy` and `TopicAdherence`. For agentic RAG, combine retrieval/generation metrics with trajectory checks: did the agent retrieve when needed, call the right tool, and stop?

## 7. Pitfalls

- **Judge variance:** LLM judges disagree across runs; fix the judge model and temperature, and repeat runs for important comparisons.
- **Small datasets:** averages over 5 questions are noise; use enough samples and inspect per-sample scores.
- **Reference quality:** wrong reference answers make recall and correctness meaningless.
- **Cost and rate limits:** each metric makes several judge calls; cache and batch.
- **Optimizing the metric, not the user:** pair scores with human review of failures.

## 8. Key takeaways

- Separate retrieval metrics (precision, recall) from generation metrics (faithfulness, relevancy).
- Use open-weight judges on Groq or local Hugging Face models.
- RAGAS gives portable metrics; LangSmith gives traces, datasets and experiment comparison.

## 9. Common mistakes

- Reporting only an end-to-end score without retrieval metrics.
- Using faithfulness alone and calling it "accuracy".
- Comparing runs judged by different models.
- Copying legacy RAGAS imports without checking the installed version.
