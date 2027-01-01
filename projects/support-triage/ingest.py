"""Embed the synthetic knowledge base and past tickets into PostgreSQL/pgvector."""

from __future__ import annotations

import json

from triage.config import load_settings
from triage.data import load_documents
from triage.store import EMBEDDING_MODEL, FastEmbedder, PostgresStore


def main() -> None:
    settings = load_settings()
    store = PostgresStore(settings.database_url, FastEmbedder(settings.embedding_cache))
    try:
        store.setup()
        result = store.replace_documents(load_documents())
        print(json.dumps({**result, "embedding_model": EMBEDDING_MODEL}))
    finally:
        store.close()


if __name__ == "__main__":
    main()
