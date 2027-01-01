"""Load and validate the bundled synthetic datasets."""

from __future__ import annotations

import json
from pathlib import Path

from triage.config import DATA
from triage.models import Document


def load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("synthetic") is not True:
        raise ValueError(f"{path.name} must be marked synthetic")
    return data


def load_documents(directory: Path = DATA) -> list[Document]:
    docs: list[Document] = []
    for filename, kind in (("kb_articles.json", "policy"), ("past_tickets.json", "ticket")):
        for item in load_json(directory / filename)["documents"]:
            docs.append(Document.model_validate({**item, "kind": kind}))
    ids = [d.id for d in docs]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate document IDs")
    return docs


def load_eval(path: Path = DATA / "eval_tickets.json") -> list[dict]:
    return load_json(path)["tickets"]
