"""Run the offline tests of the course example projects under examples/.

Each project has its own pinned environment (pyproject.toml + uv.lock), so this
script runs `uv run --locked test_offline.py` inside each project folder:

- examples/course-mcp-project       MCP tools, prompts, resources, templates, subscriptions (HTTP + stdio)
- examples/course-a2a-project       A2A card discovery and task completion (offline mode)
- examples/course-a2a-auth-project  401 in middleware, REJECTED in executor, "please book" bypass blocked
- examples/langsmith-rag-eval       offline RAG evaluation and P50/P99 latency
- examples/jpmc-interview-snippets  JPMorgan interview snippets: NumPy training loop, cosine similarity, guardrail, PSI
- examples/wipro-interview-snippets Wipro coding answers: second largest, flatten nested list, maximum
- examples/crewai-support-triage    CrewAI crew + Flow (persistence, human feedback) and the LangGraph comparison

No API keys are needed. If `uv` is not installed, the projects are run with the
current interpreter instead (their dependencies must then be installed).

    python3 scripts/test_course_examples.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = [
    "examples/course-mcp-project",
    "examples/course-a2a-project",
    "examples/course-a2a-auth-project",
    "examples/langsmith-rag-eval",
    "examples/crewai-support-triage",
    "examples/jpmc-interview-snippets",
    "examples/wipro-interview-snippets",
]


def main() -> int:
    uv = shutil.which("uv")
    env = {k: v for k, v in os.environ.items() if k not in {"GROQ_API_KEY", "OPENAI_API_KEY", "LANGSMITH_API_KEY"}}
    failed = []
    for project in PROJECTS:
        folder = ROOT / project
        cmd = [uv, "run", "--locked", "test_offline.py"] if uv else [sys.executable, "test_offline.py"]
        try:
            proc = subprocess.run(cmd, cwd=folder, env=env, capture_output=True, text=True, timeout=300)
            code, out = proc.returncode, proc.stdout + proc.stderr
        except subprocess.TimeoutExpired:
            code, out = 1, "timed out"
        summary = next((line for line in reversed(out.splitlines()) if "checks passed" in line), "no summary")
        print(f"{'PASS' if code == 0 else 'FAIL'} {project}: {summary}")
        if code != 0:
            failed.append(project)
            print(out[-3000:])
    print(f"\n{len(PROJECTS) - len(failed)}/{len(PROJECTS)} course example projects passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
