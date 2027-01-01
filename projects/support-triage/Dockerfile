FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.8 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    EMBEDDING_CACHE=/opt/fastembed

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

RUN useradd --create-home --uid 10001 app \
    && mkdir -p /opt/fastembed /app/results \
    && chown app:app /opt/fastembed /app/results

COPY --chown=app:app triage ./triage
COPY --chown=app:app data ./data
COPY --chown=app:app ingest.py eval.py ./

USER app
RUN python -c "from triage.store import FastEmbedder; FastEmbedder('/opt/fastembed').embed(['warm up'])"

ENV HF_HUB_OFFLINE=1

EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"]

CMD ["uvicorn", "triage.api:app", "--host", "0.0.0.0", "--port", "8000"]
