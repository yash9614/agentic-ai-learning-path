"""
Mini Corrective / Agentic RAG graph (LangGraph).

Flow:
  retrieve → grade documents → (if relevant) generate
                             → (if not) rewrite query → retrieve again

Uses a tiny in-memory retriever so it can run offline for the graph logic,
or swap in a real retriever.

Run:
  export GROQ_API_KEY=...
  python 01_corrective_rag_mini.py
"""

import os
from typing import Literal, TypedDict

from langchain_core.messages import HumanMessage
from langgraph.graph import END, StateGraph


class RAGState(TypedDict):
    question: str
    documents: list[str]
    generation: str
    retries: int


# --- Tiny mock knowledge base (replace with real retriever) ---
KB = {
    "ragas": "RAGAS metrics include faithfulness, answer relevancy, context precision, and context recall.",
    "hybrid": "Hybrid search combines dense vector search with BM25 keyword search, often fused with RRF.",
    "hitl": "Human-in-the-loop uses interrupt() and a checkpointer so a human can approve before side effects.",
}


def simple_retrieve(question: str) -> list[str]:
    q = question.lower()
    hits = [text for key, text in KB.items() if key in q or any(w in q for w in key.split())]
    return hits or ["No strongly matching document found."]


def get_llm():
    if os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq
        return ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    if os.getenv("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o-mini", temperature=0)
    raise SystemExit("Set GROQ_API_KEY or OPENAI_API_KEY")


# --- Nodes ---
def retrieve(state: RAGState) -> dict:
    docs = simple_retrieve(state["question"])
    return {"documents": docs, "retries": state.get("retries", 0)}


def grade(state: RAGState) -> Literal["generate", "rewrite"]:
    docs = " ".join(state["documents"]).lower()
    # Very simple grader for the demo (replace with an LLM grader in production)
    if "no strongly matching" in docs and state.get("retries", 0) < 1:
        return "rewrite"
    return "generate"


def rewrite(state: RAGState) -> dict:
    llm = get_llm()
    prompt = (
        "Rewrite this question to be clearer for retrieval. "
        "Keep it short. Question: " + state["question"]
    )
    new_q = llm.invoke([HumanMessage(content=prompt)]).content
    print(f"  rewritten → {new_q}")
    return {"question": new_q, "retries": state.get("retries", 0) + 1}


def generate(state: RAGState) -> dict:
    llm = get_llm()
    context = "\n".join(state["documents"])
    prompt = (
        f"Answer using only the context. If the context is weak, say so.\n"
        f"Context:\n{context}\n\nQuestion: {state['question']}"
    )
    answer = llm.invoke([HumanMessage(content=prompt)]).content
    return {"generation": answer}


# --- Graph ---
def build_graph():
    g = StateGraph(RAGState)
    g.add_node("retrieve", retrieve)
    g.add_node("rewrite", rewrite)
    g.add_node("generate", generate)

    g.set_entry_point("retrieve")
    g.add_conditional_edges("retrieve", grade, {"generate": "generate", "rewrite": "rewrite"})
    g.add_edge("rewrite", "retrieve")
    g.add_edge("generate", END)
    return g.compile()


if __name__ == "__main__":
    graph = build_graph()
    result = graph.invoke({"question": "What are RAGAS metrics?", "documents": [], "generation": "", "retries": 0})
    print("\n=== Final generation ===")
    print(result["generation"])
    print("retries:", result["retries"])
