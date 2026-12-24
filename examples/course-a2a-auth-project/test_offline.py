"""Offline test for the A2A auth project. No LLM or external keys needed.

    uv run test_offline.py

Generates fresh demo keys in a temporary folder, starts hotel_agent.py, and checks:
- the agent card is public (readable without a key)
- missing key and wrong key -> HTTP 401 from the middleware
- reader key + search -> COMPLETED
- reader key + book -> REJECTED in the executor
- reader key + "please book ..." asking for book_hotel -> REJECTED (the course's
  startswith("book") check would have treated this as a search)
- reader key + no skill named -> REJECTED (no permission inferred from text)
- reader key + "Book ..." but asking for search_hotels -> COMPLETED as a search, no booking
- booker key + book -> COMPLETED
"""

import asyncio
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

import travel_agent

HERE = Path(__file__).parent
results: list[tuple[str, bool]] = []


def check(name: str, ok: bool) -> None:
    results.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


async def run(port: int) -> None:
    async with httpx.AsyncClient(timeout=10) as http:
        r = await http.get(f"http://127.0.0.1:{port}/.well-known/agent-card.json")
    check("agent card is public (200 without a key)", r.status_code == 200)

    card, header = await travel_agent.read_card()
    reader, booker = os.environ["HOTEL_READER_KEY"], os.environ["HOTEL_BOOKER_KEY"]
    send = travel_agent.send

    out, _ = await send(card, header, "no key", None, "Hotels in Tokyo?", "search_hotels")
    check("missing key -> 401 in middleware", out == "401")
    out, _ = await send(card, header, "wrong key", "not-a-real-key", "Hotels in Tokyo?", "search_hotels")
    check("wrong key -> 401 in middleware", out == "401")
    out, _ = await send(card, header, "reader", reader, "Hotels in Tokyo?", "search_hotels")
    check("reader + search_hotels -> COMPLETED", out == "COMPLETED")
    out, _ = await send(card, header, "reader", reader, "Book Sakura Inn for 1 night", "book_hotel")
    check("reader + book_hotel -> REJECTED in executor", out == "REJECTED")
    out, _ = await send(card, header, "reader bypass", reader, "please book Sakura Inn for 1 night", "book_hotel")
    check("'please book...' bypass attempt -> REJECTED", out == "REJECTED")
    out, _ = await send(card, header, "reader no skill", reader, "please book Sakura Inn", None)
    check("no skill named -> REJECTED (nothing inferred from text)", out == "REJECTED")
    out, detail = await send(card, header, "reader text says Book", reader, "Book Sakura Inn for 1 night", "search_hotels")
    check("text starts with Book but skill is search -> search result, not a booking", out == "COMPLETED" and "Booked" not in detail)
    out, detail = await send(card, header, "booker", booker, "Book Sakura Inn for 1 night", "book_hotel")
    check("booker + book_hotel -> COMPLETED", out == "COMPLETED" and "Booked" in detail)


def main() -> int:
    port = free_port()
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, HOTEL_PORT=str(port), HOTEL_PUBLIC_URL=f"http://127.0.0.1:{port}", HOTEL_AGENT_URL=f"http://127.0.0.1:{port}")
        # Fresh random keys for this test run; only their SHA-256 hashes are written to disk.
        import hashlib
        import json
        import secrets

        env["HOTEL_READER_KEY"] = secrets.token_urlsafe(32)
        env["HOTEL_BOOKER_KEY"] = secrets.token_urlsafe(32)
        digest = lambda k: hashlib.sha256(k.encode()).hexdigest()
        keys = {
            digest(env["HOTEL_READER_KEY"]): {"client": "travel-reader", "scopes": ["hotels:search"]},
            digest(env["HOTEL_BOOKER_KEY"]): {"client": "travel-booker", "scopes": ["hotels:search", "hotels:book"]},
        }
        (Path(tmp) / "api_keys.json").write_text(json.dumps(keys))
        env["HOTEL_API_KEYS_FILE"] = str(Path(tmp) / "api_keys.json")
        os.environ.update({k: env[k] for k in ("HOTEL_AGENT_URL", "HOTEL_READER_KEY", "HOTEL_BOOKER_KEY")})
        travel_agent.HOTEL_AGENT_URL = env["HOTEL_AGENT_URL"]
        proc = subprocess.Popen([sys.executable, str(HERE / "hotel_agent.py")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(60):
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                        break
                except OSError:
                    time.sleep(0.25)
            asyncio.run(run(port))
        finally:
            proc.terminate()
            proc.wait(timeout=10)
    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
