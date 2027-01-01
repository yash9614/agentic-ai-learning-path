"""Offline test for the course A2A project. Runs the agents in offline mode (no LLM key).

    uv run test_offline.py

Starts weather_agent.py and hotel_agent.py on free ports and checks:
- both public agent cards can be discovered and name the right agent
- a weather question and a hotel question each end in COMPLETED with an artifact
- travel_agent.py runs its three questions end to end
"""

import asyncio
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx

HERE = Path(__file__).parent
results: list[tuple[str, bool]] = []


def check(name: str, ok: bool) -> None:
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_port(port: int) -> None:
    for _ in range(120):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return
        except OSError:
            time.sleep(0.25)
    raise RuntimeError(f"port {port} did not open")


async def ask(url: str, question: str) -> tuple[str, str]:
    from a2a.client import A2ACardResolver, ClientConfig, create_client
    from a2a.helpers import get_artifact_text, new_text_message
    from a2a.types import Role, SendMessageRequest, TaskState

    async with httpx.AsyncClient(timeout=60) as http:
        card = await A2ACardResolver(http, url).get_agent_card()
        client = await create_client(card, ClientConfig(httpx_client=http))
        answer, state = "", ""
        async for ev in client.send_message(SendMessageRequest(message=new_text_message(question, role=Role.ROLE_USER))):
            if ev.HasField("artifact_update"):
                answer += get_artifact_text(ev.artifact_update.artifact)
            elif ev.HasField("status_update"):
                state = TaskState.Name(ev.status_update.status.state).replace("TASK_STATE_", "")
            elif ev.HasField("task"):
                state = TaskState.Name(ev.task.status.state).replace("TASK_STATE_", "")
                for a in ev.task.artifacts:
                    answer = answer or get_artifact_text(a)
    return state, answer


def main() -> int:
    wp, hp = free_port(), free_port()
    env = dict(os.environ)
    for k in ("GROQ_API_KEY", "OPENAI_API_KEY"):
        env.pop(k, None)  # force offline mode regardless of the caller's environment
    procs = []
    # Run both agents on free ports; each agent card advertises the port chosen here.
    for module, port in (("weather_agent", wp), ("hotel_agent", hp)):
        url = f"http://127.0.0.1:{port}"
        agent_env = dict(env)
        prefix = module.removesuffix("_agent").upper()
        agent_env[f"{prefix}_AGENT_URL"] = url
        agent_env[f"{prefix}_AGENT_PORT"] = str(port)
        procs.append(subprocess.Popen([sys.executable, str(HERE / f"{module}.py")], cwd=HERE, env=agent_env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    try:
        wait_port(wp)
        wait_port(hp)
        for port, name in ((wp, "Weather Agent"), (hp, "Hotel Agent")):
            card = httpx.get(f"http://127.0.0.1:{port}/.well-known/agent-card.json", timeout=10).json()
            check(f"card discovered without credentials: {card.get('name')}", card.get("name") == name)
        state, answer = asyncio.run(ask(f"http://127.0.0.1:{wp}", "What's the weather like in Paris?"))
        check(f"weather task -> {state}: {answer}", state == "COMPLETED" and "18C" in answer)
        state, answer = asyncio.run(ask(f"http://127.0.0.1:{hp}", "Find me a cheap hotel in Tokyo."))
        check(f"hotel task -> {state}: {answer}", state == "COMPLETED" and "Sakura Inn" in answer)
        env2 = dict(env, WEATHER_AGENT_URL=f"http://127.0.0.1:{wp}", HOTEL_AGENT_URL=f"http://127.0.0.1:{hp}")
        out = subprocess.run([sys.executable, str(HERE / "travel_agent.py")], cwd=HERE, env=env2, capture_output=True, text=True, timeout=120)
        check("travel_agent.py exit 0 and answered all three questions", out.returncode == 0 and out.stdout.count("TRAVEL AGENT") == 3 and "Beach Shack" in out.stdout and "31C" in out.stdout)
    finally:
        for p in procs:
            p.terminate()
            p.wait(timeout=10)
    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
