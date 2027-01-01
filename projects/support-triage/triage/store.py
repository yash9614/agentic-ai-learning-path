"""Embeddings, pgvector knowledge base, ticket register and an in-memory equivalent."""

from __future__ import annotations

import hashlib
import re
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any, Protocol

import numpy as np
import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector
from psycopg import sql
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from psycopg_pool import ConnectionPool

from triage.models import Document

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
DIM = 384

CONTRACTIONS = {
    "can't": "cannot", "won't": "will not", "don't": "do not", "didn't": "did not",
    "doesn't": "does not", "isn't": "is not", "aren't": "are not", "wasn't": "was not",
    "haven't": "have not", "hasn't": "has not", "i'm": "i am", "i've": "i have",
    "it's": "it is", "couldn't": "could not",
}


def clean_text(text: str) -> str:
    """Light normalization that keeps the customer's wording intact."""
    text = text.replace("’", "'").replace("‘", "'")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    pattern = re.compile(r"\b(" + "|".join(re.escape(k) for k in CONTRACTIONS) + r")\b", re.IGNORECASE)
    text = pattern.sub(lambda m: CONTRACTIONS[m.group(0).lower()], text)
    return re.sub(r"\s+", " ", text).strip()


def chunk_document(doc: Document, max_chars: int = 1200) -> list[dict[str, Any]]:
    """Split on paragraphs, then on words for unusually long paragraphs."""
    parts: list[str] = []
    for paragraph in doc.content.split("\n"):
        paragraph = clean_text(paragraph)
        while len(paragraph) > max_chars:
            cut = paragraph.rfind(" ", 0, max_chars)
            if cut <= 0:
                cut = max_chars
            parts.append(paragraph[:cut])
            paragraph = paragraph[cut:].strip()
        if paragraph:
            parts.append(paragraph)
    merged: list[str] = []
    for part in parts:
        if merged and len(merged[-1]) + 1 + len(part) <= max_chars:
            merged[-1] += " " + part
        else:
            merged.append(part)
    chunks = []
    for i, content in enumerate(merged):
        chunks.append({**doc.model_dump(), "chunk_id": f"{doc.id}:{i}", "content": content})
    return chunks


class Embedder(Protocol):
    name: str

    def embed(self, texts: list[str]) -> np.ndarray: ...


class FastEmbedder:
    """Local, open-weight ONNX embeddings on CPU."""

    name = EMBEDDING_MODEL

    def __init__(self, cache_dir: str):
        self.cache_dir = cache_dir
        self._model = None
        self._lock = threading.Lock()

    def embed(self, texts: list[str]) -> np.ndarray:
        with self._lock:
            if self._model is None:
                from fastembed import TextEmbedding

                self._model = TextEmbedding(
                    self.name, cache_dir=self.cache_dir, providers=["CPUExecutionProvider"]
                )
            vectors = np.asarray(list(self._model.embed(texts)), dtype=np.float32)
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        return vectors / np.maximum(norms, 1e-12)


def build_index(docs: list[Document], embedder: Embedder) -> tuple[list[dict], np.ndarray]:
    chunks = [c for d in docs for c in chunk_document(d)]
    if not chunks:
        raise ValueError("No documents to ingest")
    vectors = embedder.embed([clean_text(f"{c['title']}. {c['content']}") for c in chunks])
    return chunks, vectors


def _matches(c: dict, kind: str, category: str | None, severity: str | None) -> bool:
    return (
        c["kind"] == kind
        and (category is None or c["category"] == category)
        and (severity is None or c["severity"] == severity)
    )


class MemoryStore:
    """Non-durable store for unit tests and optional local evaluation."""

    def __init__(self, embedder: Embedder):
        self.embedder = embedder
        self.chunks: list[dict] = []
        self.vectors = np.zeros((0, DIM), dtype=np.float32)
        self.tickets: dict[str, dict] = {}
        self._guard = threading.Lock()
        self._locks: dict[str, threading.RLock] = {}

    def setup(self) -> None:
        pass

    def replace_documents(self, docs: list[Document]) -> dict[str, int]:
        chunks, vectors = build_index(docs, self.embedder)
        with self._guard:
            self.chunks, self.vectors = chunks, vectors
        return {"documents": len(docs), "chunks": len(chunks)}

    def search(self, query: str, kind: str, k: int = 3, category: str | None = None,
               severity: str | None = None) -> list[dict]:
        q = self.embedder.embed([clean_text(query)])[0]
        with self._guard:
            chunks, vectors = self.chunks, self.vectors
            scores = vectors @ q if chunks else []
        order = sorted(range(len(chunks)), key=lambda i: (-float(scores[i]), chunks[i]["chunk_id"]))
        result: dict[str, dict] = {}
        for i in order:
            c = chunks[i]
            if _matches(c, kind, category, severity) and c["id"] not in result:
                result[c["id"]] = {**c, "score": round(float(scores[i]), 4)}
            if len(result) >= k:
                break
        return list(result.values())

    @contextmanager
    def lock(self, thread_id: str) -> Iterator[None]:
        with self._guard:
            lock = self._locks.setdefault(thread_id, threading.RLock())
        if not lock.acquire(blocking=False):
            raise BusyError(thread_id)
        try:
            yield
        finally:
            lock.release()

    def get_ticket(self, thread_id: str) -> dict | None:
        with self._guard:
            t = self.tickets.get(thread_id)
            return dict(t) if t else None

    def save_ticket(self, thread_id: str, ticket: dict) -> None:
        with self._guard:
            self.tickets[thread_id] = dict(ticket)

    def list_tickets(self, status: str) -> list[tuple[str, dict]]:
        with self._guard:
            return [(k, dict(v)) for k, v in self.tickets.items() if v["status"] == status]

    def health(self) -> dict:
        return {"pgvector": None, "knowledge_documents": len({c["id"] for c in self.chunks})}

    def close(self) -> None:
        pass


class BusyError(RuntimeError):
    """Another request is currently processing the same ticket."""


SCHEMA = f"""
CREATE TABLE IF NOT EXISTS triage_knowledge (
    chunk_id TEXT PRIMARY KEY,
    doc_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('policy', 'ticket')),
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    category TEXT NOT NULL,
    severity TEXT NOT NULL,
    related_policy TEXT,
    embedding_model TEXT NOT NULL,
    embedding vector({DIM}) NOT NULL
);
CREATE INDEX IF NOT EXISTS triage_knowledge_metadata_idx
    ON triage_knowledge (kind, category, severity);
CREATE INDEX IF NOT EXISTS triage_knowledge_embedding_idx
    ON triage_knowledge USING hnsw (embedding vector_cosine_ops);
CREATE TABLE IF NOT EXISTS triage_tickets (
    thread_id TEXT PRIMARY KEY,
    data JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS triage_tickets_status_idx
    ON triage_tickets ((data ->> 'status'));
"""


def _lock_key(value: str) -> int:
    return int.from_bytes(hashlib.sha256(value.encode()).digest()[:8], "big", signed=True)


class PostgresStore:
    def __init__(self, database_url: str, embedder: Embedder):
        self.database_url = database_url
        self.embedder = embedder
        self.pool: ConnectionPool | None = None

    def _connect(self):
        return psycopg.connect(self.database_url, autocommit=True, connect_timeout=5, row_factory=dict_row)

    def setup(self) -> None:
        with self._connect() as conn:
            conn.execute("SELECT pg_advisory_lock(%s)", (_lock_key("triage-schema"),))
            try:
                conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
                with conn.transaction():
                    conn.execute(SCHEMA)
                from langgraph.checkpoint.postgres import PostgresSaver

                # Checkpoint migrations include CREATE INDEX CONCURRENTLY; run outside a transaction.
                PostgresSaver(conn).setup()
            finally:
                conn.execute("SELECT pg_advisory_unlock(%s)", (_lock_key("triage-schema"),))

        def configure(conn):
            register_vector(conn)

        self.pool = ConnectionPool(
            self.database_url,
            min_size=1,
            max_size=10,
            open=True,
            kwargs={
                "autocommit": True,
                "prepare_threshold": 0,
                "row_factory": dict_row,
                "connect_timeout": 5,
            },
            configure=configure,
            check=ConnectionPool.check_connection,
            timeout=10,
        )
        self.pool.wait(timeout=15)

    @contextmanager
    def connection(self):
        if self.pool is None:
            self.setup()
        assert self.pool is not None
        with self.pool.connection() as conn:
            yield conn

    def replace_documents(self, docs: list[Document]) -> dict[str, int]:
        # Embed before opening the transaction so readers keep seeing the old index.
        chunks, vectors = build_index(docs, self.embedder)
        with self.connection() as conn, conn.transaction():
            conn.execute("SELECT pg_advisory_xact_lock(%s)", (_lock_key("triage-ingest"),))
            for c, v in zip(chunks, vectors, strict=True):
                conn.execute(
                    """
                    INSERT INTO triage_knowledge
                      (chunk_id, doc_id, kind, title, content, category, severity,
                       related_policy, embedding_model, embedding)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT (chunk_id) DO UPDATE SET
                      doc_id=EXCLUDED.doc_id, kind=EXCLUDED.kind, title=EXCLUDED.title,
                      content=EXCLUDED.content, category=EXCLUDED.category,
                      severity=EXCLUDED.severity, related_policy=EXCLUDED.related_policy,
                      embedding_model=EXCLUDED.embedding_model, embedding=EXCLUDED.embedding
                    """,
                    (c["chunk_id"], c["id"], c["kind"], c["title"], c["content"], c["category"],
                     c["severity"], c["related_policy"], self.embedder.name, Vector(v)),
                )
            conn.execute(
                "DELETE FROM triage_knowledge WHERE NOT (chunk_id = ANY(%s))",
                ([c["chunk_id"] for c in chunks],),
            )
        return {"documents": len(docs), "chunks": len(chunks)}

    def search(self, query: str, kind: str, k: int = 3, category: str | None = None,
               severity: str | None = None) -> list[dict]:
        q = Vector(self.embedder.embed([clean_text(query)])[0])
        clauses = [sql.SQL("kind = %s"), sql.SQL("embedding_model = %s")]
        params: list[Any] = [kind, self.embedder.name]
        if category is not None:
            clauses.append(sql.SQL("category = %s"))
            params.append(category)
        if severity is not None:
            clauses.append(sql.SQL("severity = %s"))
            params.append(severity)
        # Exact scan: deterministic for this small corpus and unaffected by filtered HNSW recall.
        statement = sql.SQL(
            """
            SELECT * FROM (
                SELECT DISTINCT ON (doc_id)
                    doc_id AS id, chunk_id, kind, title, content, category, severity,
                    related_policy, 1 - ((embedding <=> %s)) AS score
                FROM triage_knowledge
                WHERE {where}
                ORDER BY doc_id, embedding <=> %s, chunk_id
            ) AS best
            ORDER BY score DESC, id
            LIMIT %s
            """
        ).format(where=sql.SQL(" AND ").join(clauses))
        with self.connection() as conn:
            rows = conn.execute(statement, [q, *params, q, k]).fetchall()
        return [{**r, "score": round(float(r["score"]), 4)} for r in rows]

    @contextmanager
    def lock(self, thread_id: str) -> Iterator[None]:
        # A dedicated connection prevents held locks from exhausting the query pool.
        key = _lock_key("triage-ticket:" + thread_id)
        with self._connect() as conn:
            row = conn.execute("SELECT pg_try_advisory_lock(%s) AS ok", (key,)).fetchone()
            if not row or not row["ok"]:
                raise BusyError(thread_id)
            try:
                yield
            finally:
                conn.execute("SELECT pg_advisory_unlock(%s)", (key,))

    def get_ticket(self, thread_id: str) -> dict | None:
        with self.connection() as conn:
            row = conn.execute(
                "SELECT data FROM triage_tickets WHERE thread_id = %s", (thread_id,)
            ).fetchone()
        return row["data"] if row else None

    def save_ticket(self, thread_id: str, ticket: dict) -> None:
        with self.connection() as conn:
            conn.execute(
                """
                INSERT INTO triage_tickets (thread_id, data) VALUES (%s, %s)
                ON CONFLICT (thread_id) DO UPDATE SET data = EXCLUDED.data, updated_at = now()
                """,
                (thread_id, Jsonb(ticket)),
            )

    def list_tickets(self, status: str) -> list[tuple[str, dict]]:
        with self.connection() as conn:
            rows = conn.execute(
                "SELECT thread_id, data FROM triage_tickets WHERE data ->> 'status' = %s "
                "ORDER BY created_at, thread_id",
                (status,),
            ).fetchall()
        return [(r["thread_id"], r["data"]) for r in rows]

    def health(self) -> dict:
        # Independent check: /health still works if the app started while the DB was down.
        with self._connect() as conn:
            ext = conn.execute("SELECT extversion FROM pg_extension WHERE extname='vector'").fetchone()
            if not ext:
                raise RuntimeError("pgvector extension is not installed")
            count = conn.execute("SELECT count(DISTINCT doc_id) AS n FROM triage_knowledge").fetchone()
        return {"pgvector": ext["extversion"], "knowledge_documents": int(count["n"])}

    def close(self) -> None:
        if self.pool is not None:
            self.pool.close()
            self.pool = None
