"""pgvector as a vector store for agentic RAG, via langchain-postgres PGVector.

Needs:  pip install langchain-postgres langchain-huggingface sentence-transformers
        docker run -d --name pgvector -e POSTGRES_PASSWORD=postgres -p 5432:5432 pgvector/pgvector:pg17
Env:    DATABASE_URL (SQLAlchemy form, default below)

Embeddings run locally with the open-weight Hugging Face model BAAI/bge-small-en-v1.5
(384 dimensions), so no paid embedding API is needed.

Run:  python pgvector_store.py
"""
import os

from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_postgres import PGVector

CONNECTION = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@127.0.0.1:5432/postgres")

DOCS = [
    Document(page_content="Refunds are available within 7 days if the course is not completed.",
             metadata={"topic": "refunds", "tenant": "acme"}),
    Document(page_content="Support answers technical tickets within one business day.",
             metadata={"topic": "support", "tenant": "acme"}),
    Document(page_content="LangGraph persists state with checkpointers keyed by thread_id.",
             metadata={"topic": "langgraph", "tenant": "globex"}),
]


def main():
    embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5",
                                       encode_kwargs={"normalize_embeddings": True})
    store = PGVector(
        embeddings=embeddings,
        collection_name="agentic_rag_docs",
        connection=CONNECTION,
        use_jsonb=True,
    )
    store.add_documents(DOCS)

    print("similarity search:")
    for doc in store.similarity_search("How long do I have to ask for a refund?", k=2):
        print("  ", doc.metadata["topic"], "-", doc.page_content)

    print("filtered by tenant (metadata filter pushed into SQL):")
    for doc in store.similarity_search("checkpointer", k=2, filter={"tenant": {"$eq": "acme"}}):
        print("  ", doc.metadata, "-", doc.page_content)

    retriever = store.as_retriever(search_type="mmr", search_kwargs={"k": 2, "fetch_k": 3})
    print("retriever:", [d.metadata["topic"] for d in retriever.invoke("support response time")])


if __name__ == "__main__":
    main()
