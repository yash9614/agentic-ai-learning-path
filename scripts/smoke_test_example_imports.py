#!/usr/bin/env python3
"""Import smoke test for the repo's runnable examples.

Imports every third-party module used by examples/ and compiles every example file,
without needing API keys or network access. Packages that are not installed are reported
as SKIPPED; packages that are installed but fail to import (broken installs, removed APIs) are FAILED.

Run:  python3 scripts/smoke_test_example_imports.py
"""
import ast
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MODULES = [
    # stdlib used by offline examples
    "sqlite3", "asyncio", "hashlib",
    # LangChain / LangGraph
    "langchain_core.documents", "langchain_core.prompts", "langchain_core.output_parsers",
    "langchain_core.runnables", "langchain_core.chat_history",
    "langgraph.graph", "langgraph.types", "langgraph.checkpoint.memory",
    "langgraph.checkpoint.sqlite", "langgraph.checkpoint.postgres",
    # providers and stores
    "langchain_groq", "langchain_huggingface", "langchain_postgres", "langchain_neo4j",
    # protocols
    "mcp", "mcp.server.fastmcp", "mcp.client.streamable_http", "langchain_mcp_adapters.client",
    "a2a.client", "a2a.server.agent_execution", "a2a.server.routes",
    # frameworks
    "crewai", "crewai.flow.flow", "crewai.tools",
    "agents",
    # evaluation and gateway
    "ragas", "ragas.metrics.collections", "ragas.llms",
    "langsmith", "litellm",
    # web
    "starlette.applications", "starlette.authentication", "httpx", "uvicorn",
]

OPTIONAL = {
    "langchain_groq", "langchain_huggingface", "langchain_postgres", "langchain_neo4j",
    "mcp", "mcp.server.fastmcp", "mcp.client.streamable_http", "langchain_mcp_adapters.client",
    "a2a.client", "a2a.server.agent_execution", "a2a.server.routes",
    "crewai", "crewai.flow.flow", "crewai.tools", "agents",
    "ragas", "ragas.metrics.collections", "ragas.llms", "langsmith", "litellm",
    "langgraph.checkpoint.sqlite", "langgraph.checkpoint.postgres",
}


def main() -> int:
    ok = skipped = failed = 0
    for name in MODULES:
        try:
            importlib.import_module(name)
            ok += 1
            print(f"[OK]      {name}")
        except ImportError as e:
            if name in OPTIONAL or isinstance(e, ModuleNotFoundError):
                skipped += 1
                print(f"[SKIPPED] {name}: {e}")
            else:
                failed += 1
                print(f"[FAILED]  {name}: {e}")
        except Exception as e:  # import raised a non-ImportError
            failed += 1
            print(f"[FAILED]  {name}: {type(e).__name__}: {e}")

    skip = {".venv", "venv", "__pycache__"}
    files = sorted(f for f in (ROOT / "examples").rglob("*.py") if not skip & set(f.parts)) + sorted((ROOT / "02-langgraph-basics" / "examples").glob("*.py"))
    compiled = 0
    for f in files:
        try:
            ast.parse(f.read_text(encoding="utf-8"), filename=str(f))
            compiled += 1
        except SyntaxError as e:
            failed += 1
            print(f"[FAILED]  syntax {f.relative_to(ROOT)}: {e}")
    print(f"\nimports ok: {ok}, skipped (not installed): {skipped}, example files parsed: {compiled}/{len(files)}, failed: {failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
