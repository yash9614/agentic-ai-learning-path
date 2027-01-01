from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import replace

import psycopg
import pytest
from conftest import FakeEmbedder
from fastapi.testclient import TestClient
from psycopg.conninfo import conninfo_to_dict

from triage.api import create_app
from triage.config import ROOT, Settings
from triage.data import load_documents
from triage.models import TriageRequest
from triage.reasoning import Reasoner
from triage.runtime import Runtime
from triage.service import Conflict, TriageService
from triage.store import BusyError, PostgresStore

pytestmark = pytest.mark.integration

REFUND = {"text": "I returned my jacket and I want a refund.", "hitl": True, "synthetic": True}


@pytest.fixture
def database():
    url = os.getenv("TEST_DATABASE_URL", "").strip()
    if not url:
        pytest.skip("Set TEST_DATABASE_URL to a dedicated PostgreSQL database with pgvector")
    name = conninfo_to_dict(url).get("dbname", "")
    if not name.endswith("_test"):
        pytest.fail("TEST_DATABASE_URL database name must end in _test; these tests erase it")
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")
    return url


@pytest.fixture
def pg(database):
    store = PostgresStore(database, FakeEmbedder())
    store.setup()
    store.replace_documents(load_documents())
    yield store
    store.close()


def pg_service(store):
    from langgraph.checkpoint.postgres import PostgresSaver

    settings = Settings(database_url=store.database_url, llm_mode="offline")
    return TriageService(store, Reasoner(settings), settings, PostgresSaver(store.pool))


def test_ingestion_is_idempotent_and_filters_work(pg):
    docs = load_documents()
    pg.replace_documents(docs)
    assert pg.health()["pgvector"]
    assert pg.health()["knowledge_documents"] == len(docs)
    with pg.connection() as conn:
        assert conn.execute("SELECT count(*) AS n FROM triage_knowledge").fetchone()["n"] == len(docs)

    hits = pg.search("I forgot my password", "policy", k=3)
    assert hits[0]["id"] == "KB-ACC-PASS"
    filtered = pg.search("password", "policy", k=3, category="billing", severity="low")
    assert [d["id"] for d in filtered] == ["KB-BIL-INV"]
    assert pg.search("password", "ticket", k=3)[0]["kind"] == "ticket"

    pg.replace_documents(docs[:2])
    assert pg.health()["knowledge_documents"] == 2
    pg.replace_documents(docs)


def test_api_idempotency_streaming_and_locks(pg):
    svc = pg_service(pg)
    with TestClient(create_app(svc)) as client:
        assert client.get("/health").status_code == 200
        payload = {**REFUND, "ticket_id": "integration-1"}
        first = client.post("/triage", json=payload)
        assert first.status_code == 200
        assert first.json()["status"] == "pending_approval"
        assert client.post("/triage", json=payload).json() == first.json()
        changed = {**payload, "text": "Some other ticket text"}
        assert client.post("/triage", json=changed).status_code == 409

        other = PostgresStore(pg.database_url, pg.embedder)
        with pg.lock("integration-1"):
            with pytest.raises(BusyError):
                with other.lock("integration-1"):
                    pass

        stream = client.post("/triage/stream", json={"text": "I forgot my password", "synthetic": True})
        assert "event: message" in stream.text and "event: final" in stream.text
        result = client.post("/resume", json={
            "thread_id": "integration-1", "decision": "reject", "reviewer": "reviewer"
        })
        assert result.json()["status"] == "rejected"


def test_recovery_after_failure_during_initial_run(pg, monkeypatch):
    svc = pg_service(pg)
    request = TriageRequest(text="I forgot my password", ticket_id="recover", synthetic=True)
    original = svc.reasoner.classify

    def fail(state):
        raise RuntimeError("simulated crash")

    monkeypatch.setattr(svc.reasoner, "classify", fail)
    with pytest.raises(RuntimeError, match="simulated crash"):
        svc.submit(request)
    assert svc.get("recover").status == "running"
    monkeypatch.setattr(svc.reasoner, "classify", original)
    assert svc.submit(request).status == "completed"


def test_recovery_after_review_was_recorded(pg, monkeypatch):
    from triage.models import ResumeRequest

    svc = pg_service(pg)
    svc.submit(TriageRequest(**REFUND, ticket_id="review-recover"))
    review = ResumeRequest(thread_id="review-recover", decision="approve", reviewer="r")
    with monkeypatch.context() as m:
        def fail(*args, **kwargs):
            raise RuntimeError("simulated crash")
        m.setattr(svc.graph, "invoke", fail)
        with pytest.raises(RuntimeError, match="simulated crash"):
            svc.resume(review)

    with pytest.raises(Conflict):
        svc.resume(ResumeRequest(thread_id="review-recover", decision="reject", reviewer="r"))
    assert svc.resume(review).status == "approved"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def http(base: str, path: str, payload=None, timeout=30):
    data = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(
        base + path, data=data, headers={"Content-Type": "application/json"},
        method="GET" if payload is None else "POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def test_approval_survives_real_process_restart(database, tmp_path):
    """Use real embeddings, real pgvector and two separate uvicorn processes."""
    env = {
        **os.environ,
        "DATABASE_URL": database,
        "LLM_MODE": "offline",
        "GROQ_API_KEY": "",
        "LANGSMITH_TRACING": "false",
        "HITL_DEFAULT": "false",
        "PYTHONPATH": str(ROOT),
    }
    # The default embedding cache is shared with the other local and CI runs.
    subprocess.run(
        [sys.executable, "ingest.py"], cwd=ROOT, env=env, check=True,
        capture_output=True, text=True, timeout=180,
    )
    port = free_port()
    base = f"http://127.0.0.1:{port}"
    log_path = tmp_path / "server.log"

    def start():
        log = open(log_path, "ab")
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "triage.api:app",
             "--host", "127.0.0.1", "--port", str(port)],
            cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
        )
        log.close()
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            if process.poll() is not None:
                pytest.fail("Server exited:\n" + log_path.read_text())
            try:
                status, _ = http(base, "/health", timeout=2)
                if status == 200:
                    return process
            except (OSError, urllib.error.URLError):
                pass
            time.sleep(0.2)
        process.kill()
        process.wait(timeout=10)
        pytest.fail("Server did not start:\n" + log_path.read_text())

    def stop(process, crash=False):
        if process is not None and process.poll() is None:
            if crash:
                process.kill()
            else:
                process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)

    process = None
    try:
        process = start()
        first_pid = process.pid
        status, paused = http(base, "/triage", {**REFUND, "ticket_id": "restart-approve"})
        assert status == 200 and paused["status"] == "pending_approval"
        status, second = http(base, "/triage", {
            "text": "Someone hacked my account.", "hitl": True,
            "synthetic": True, "ticket_id": "restart-reject",
        })
        assert status == 200 and second["status"] == "pending_approval"

        stop(process, crash=True)  # No graceful shutdown: only committed database state remains.
        assert process.poll() is not None
        assert pg_checkpoints(database, "restart-approve") > 0

        process = start()
        assert process.pid != first_pid
        status, restored = http(base, "/tickets/restart-approve")
        assert status == 200
        assert restored == paused
        _, pending = http(base, "/approvals")
        assert {p["thread_id"] for p in pending["items"]} == {"restart-approve", "restart-reject"}

        status, approved = http(base, "/resume", {
            "thread_id": "restart-approve", "decision": "approve", "reviewer": "restart-reviewer"
        })
        assert status == 200
        assert approved["status"] == "approved"
        assert approved["action"] == "simulated_refund_approved"
        assert approved["final_response"] == paused["suggestion"]

        status, rejected = http(base, "/resume", {
            "thread_id": "restart-reject", "decision": "reject", "reviewer": "restart-reviewer"
        })
        assert status == 200 and rejected["status"] == "rejected"
        assert http(base, "/approvals")[1]["count"] == 0
        assert http(base, "/resume", {
            "thread_id": "restart-approve", "decision": "approve", "reviewer": "restart-reviewer"
        })[0] == 409
    finally:
        stop(process)


def pg_checkpoints(database: str, thread_id: str) -> int:
    with psycopg.connect(database) as conn:
        return conn.execute(
            "SELECT count(*) FROM checkpoints WHERE thread_id = %s", (thread_id,)
        ).fetchone()[0]


def test_app_recovers_when_database_starts_later(database, monkeypatch):
    settings = Settings(database_url=database, llm_mode="offline")
    original = Runtime.open
    state = {"down": True}

    def open_runtime(self):
        if state["down"]:
            raise psycopg.OperationalError("database is down")
        return original(self)

    monkeypatch.setattr(Runtime, "open", open_runtime)
    monkeypatch.setattr("triage.api.load_settings", lambda: replace(settings))
    with TestClient(create_app()) as client:
        assert client.get("/health").status_code == 503
        assert client.post("/triage", json=REFUND).status_code == 503
        state["down"] = False
        assert client.get("/health").status_code == 200
