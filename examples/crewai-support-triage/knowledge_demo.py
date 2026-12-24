"""CrewAI knowledge sources over the small synthetic files in knowledge/.

Knowledge is indexed once and searched before tasks; it is different from
memory (what a crew remembers across runs) and from a RAG tool (the agent
decides when to search).

The default embedder needs OPENAI_API_KEY, so this demo uses a local
sentence-transformer model (BAAI/bge-small-en-v1.5) and stores vectors in
CrewAI's default local store. Needs the `chromadb` extra (crewai[chromadb]).

  uv run knowledge_demo.py
"""

from crewai.knowledge.knowledge import Knowledge
from crewai.knowledge.source.csv_knowledge_source import CSVKnowledgeSource
from crewai.knowledge.source.json_knowledge_source import JSONKnowledgeSource
from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource

LOCAL_EMBEDDER = {"provider": "sentence-transformer", "config": {"model_name": "BAAI/bge-small-en-v1.5"}}


def build_knowledge() -> Knowledge:
    # File paths are relative to the ./knowledge directory.
    sources = [
        TextFileKnowledgeSource(file_paths=["hr_policy.txt"]),
        CSVKnowledgeSource(file_paths=["feedback.csv"]),
        JSONKnowledgeSource(file_paths=["company_info.json"]),
    ]
    knowledge = Knowledge(sources=sources, collection_name="support_triage", embedder=LOCAL_EMBEDDER)
    knowledge.add_sources()
    return knowledge


def main() -> None:
    knowledge = build_knowledge()
    for question in ("How many days of paid leave do employees get?", "What do customers say about notifications?"):
        print(f"Q: {question}")
        for hit in knowledge.query([question], results_limit=1):
            print("  ->", " ".join(str(hit.get("content", "")).split())[:140])


if __name__ == "__main__":
    main()
