"""Evaluate a small RAG dataset with RAGAS 0.4 collection metrics and an open-weight judge on Groq.

Needs:  pip install ragas openai langchain-huggingface sentence-transformers
Env:    GROQ_API_KEY (judge LLM through Groq's OpenAI-compatible endpoint)
        RAGAS_JUDGE_MODEL overrides the judge (default: llama-3.3-70b-versatile)

Metrics:
  Faithfulness       answer claims supported by retrieved context   (no reference needed)
  AnswerRelevancy    answer addresses the question                  (no reference needed; uses embeddings)
  ContextPrecision   relevant chunks ranked near the top            (needs reference)
  ContextRecall      reference claims covered by retrieved context  (needs reference)

Without GROQ_API_KEY the script prints the dataset and exits.
Run:  python ragas_eval_groq.py
"""
import os

SAMPLES = [
    {
        "user_input": "What is the refund window?",
        "retrieved_contexts": ["Refunds are available within 7 days of purchase if the course is not completed."],
        "response": "You can request a refund within 7 days of purchase, as long as the course is not completed.",
        "reference": "Refunds are available within 7 days of purchase if the course is not completed.",
    },
    {
        "user_input": "How quickly does support answer technical tickets?",
        "retrieved_contexts": ["LangGraph persists state with checkpointers keyed by thread_id."],
        "response": "Support answers technical tickets within one business day.",
        "reference": "Support replies to technical tickets within one business day.",
    },
]


def main():
    if not os.getenv("GROQ_API_KEY"):
        for s in SAMPLES:
            print("sample:", s["user_input"])
        print("GROQ_API_KEY not set: skipping RAGAS scoring.")
        return

    from openai import AsyncOpenAI
    from ragas.embeddings import HuggingFaceEmbeddings
    from ragas.llms import llm_factory
    from ragas.metrics.collections import AnswerRelevancy, ContextRecall, Faithfulness
    from ragas.metrics.collections import ContextPrecisionWithReference as ContextPrecision

    client = AsyncOpenAI(base_url="https://api.groq.com/openai/v1", api_key=os.environ["GROQ_API_KEY"])
    judge = llm_factory(os.getenv("RAGAS_JUDGE_MODEL", "llama-3.3-70b-versatile"),
                        provider="openai", client=client)
    embeddings = HuggingFaceEmbeddings(model="BAAI/bge-small-en-v1.5")  # local open-weight embeddings

    faithfulness = Faithfulness(llm=judge)
    relevancy = AnswerRelevancy(llm=judge, embeddings=embeddings)
    precision = ContextPrecision(llm=judge)
    recall = ContextRecall(llm=judge)

    for s in SAMPLES:
        f = faithfulness.score(user_input=s["user_input"], response=s["response"],
                               retrieved_contexts=s["retrieved_contexts"]).value
        r = relevancy.score(user_input=s["user_input"], response=s["response"]).value
        p = precision.score(user_input=s["user_input"], reference=s["reference"],
                            retrieved_contexts=s["retrieved_contexts"]).value
        c = recall.score(user_input=s["user_input"], retrieved_contexts=s["retrieved_contexts"],
                         reference=s["reference"]).value
        print(f"{s['user_input']!r}: faithfulness={f:.2f} relevancy={r:.2f} "
              f"context_precision={p:.2f} context_recall={c:.2f}")


if __name__ == "__main__":
    main()
