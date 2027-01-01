"""FastAPI application. Run with: uvicorn triage.api:app"""

from __future__ import annotations

import logging
import threading
from contextlib import ExitStack, asynccontextmanager

import psycopg
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from psycopg_pool import PoolTimeout
from starlette.background import BackgroundTask

from triage.config import load_settings
from triage.models import (
    Health,
    PendingApprovals,
    ResumeRequest,
    TriageRequest,
    TriageResponse,
)
from triage.runtime import Runtime
from triage.service import Conflict, NotFound, TriageService, sse
from triage.store import BusyError

log = logging.getLogger(__name__)


def create_app(service: TriageService | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.service = service
        app.state.runtime = None
        app.state.open_lock = threading.Lock()
        app.state.settings = service.settings if service is not None else load_settings()
        if service is None:
            runtime = Runtime(app.state.settings)
            app.state.runtime = runtime
            try:
                app.state.service = runtime.open()
            except (psycopg.OperationalError, PoolTimeout) as exc:
                # Start anyway so /health can report the outage; retry on later requests.
                log.warning("Database unavailable at startup (%s)", type(exc).__name__)
        try:
            yield
        finally:
            if app.state.runtime is not None:
                app.state.runtime.close()

    app = FastAPI(
        title="Support Triage Agent",
        version="0.1.0",
        description="LangGraph + pgvector support triage with durable human approval.",
        lifespan=lifespan,
    )

    def get_service(request: Request) -> TriageService:
        state = request.app.state
        if state.service is None:
            with state.open_lock:
                if state.service is None:
                    state.service = state.runtime.open()
        return state.service

    @app.exception_handler(NotFound)
    async def not_found(_: Request, exc: NotFound):
        return JSONResponse(status_code=404, content={"detail": "Ticket not found"})

    @app.exception_handler(Conflict)
    async def conflict(_: Request, exc: Conflict):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(BusyError)
    async def busy(_: Request, exc: BusyError):
        return JSONResponse(status_code=409, content={"detail": "Ticket is being processed; retry later"})

    async def db_error(_: Request, exc: Exception):
        log.warning("Database request failed (%s)", type(exc).__name__)
        return JSONResponse(status_code=503, content={"detail": "Database unavailable"})

    app.add_exception_handler(psycopg.OperationalError, db_error)
    app.add_exception_handler(PoolTimeout, db_error)

    @app.get("/health", response_model=Health, responses={503: {"model": Health}})
    def health(request: Request):
        state = request.app.state
        try:
            svc = get_service(request)
            details = svc.store.health()
            return Health(status="ok", database="ok", mode=state.settings.resolved_mode, **details)
        except Exception as exc:
            log.warning("Health check failed (%s)", type(exc).__name__)
            body = Health(status="unavailable", database="unavailable", mode=state.settings.resolved_mode)
            return JSONResponse(status_code=503, content=body.model_dump())

    @app.post("/triage", response_model=TriageResponse)
    def triage(body: TriageRequest, request: Request):
        return get_service(request).submit(body)

    @app.post("/triage/stream", response_class=StreamingResponse,
              responses={200: {"content": {"text/event-stream": {}}}})
    def triage_stream(body: TriageRequest, request: Request):
        svc = get_service(request)
        stack = ExitStack()
        thread_id, graph_input, work = stack.enter_context(svc.start_ticket(body))
        released = threading.Event()
        release_guard = threading.Lock()

        def release() -> None:
            with release_guard:
                if not released.is_set():
                    released.set()
                    stack.close()

        def events():
            try:
                yield from svc.stream_events(body, thread_id, graph_input, work)
            except Exception as exc:
                log.warning("Streaming failed (%s)", type(exc).__name__)
                yield sse("error", {
                    "thread_id": thread_id,
                    "detail": "Streaming failed; retry with the same ticket_id to continue.",
                })
            finally:
                release()

        return StreamingResponse(
            events(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
            background=BackgroundTask(release),
        )

    @app.get("/tickets/{thread_id}", response_model=TriageResponse)
    def ticket(thread_id: str, request: Request):
        return get_service(request).get(thread_id)

    @app.get("/approvals", response_model=PendingApprovals)
    def approvals(request: Request):
        items = get_service(request).pending()
        return PendingApprovals(count=len(items), items=items)

    @app.post("/resume", response_model=TriageResponse)
    def resume(body: ResumeRequest, request: Request):
        return get_service(request).resume(body)

    return app


app = create_app()
