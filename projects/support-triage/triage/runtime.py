"""Create and close the production PostgreSQL runtime."""

from __future__ import annotations

from langgraph.checkpoint.postgres import PostgresSaver

from triage.config import Settings
from triage.reasoning import Reasoner
from triage.service import TriageService
from triage.store import FastEmbedder, PostgresStore


class Runtime:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.store = PostgresStore(settings.database_url, FastEmbedder(settings.embedding_cache))
        self.reasoner = Reasoner(settings)
        self.service: TriageService | None = None

    def open(self) -> TriageService:
        try:
            self.store.setup()
            self.service = TriageService(
                self.store, self.reasoner, self.settings, PostgresSaver(self.store.pool)
            )
            return self.service
        except BaseException:
            self.close()
            raise

    def close(self) -> None:
        self.store.close()
        self.service = None
