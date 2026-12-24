# Course A2A Auth Project (trimmed, runnable)

A cleaned-up version of the course `a2a_auth_project` (Telusko session *AI Evaluation & LangSmith*, 20 Dec 2026, which covers A2A security): a Hotel Agent that **authenticates** callers by API key in Starlette middleware and **authorizes** each action by scope inside the executor. No LLM is used.

## What changed from the course code

| Course version | This version | Why |
|---|---|---|
| Two demo API keys hardcoded in `travel_agent.py`, hashes committed in `api_keys.json` | `generate_keys.py` creates random keys locally; plaintext keys go to a gitignored `.env`, hashes to a gitignored `api_keys.json`; the client reads keys from env vars | No secrets in the repo |
| Authorization from message text: `question.startswith("book")` | Action-level authorization: the client names the skill in message metadata (`{"skillId": "book_hotel"}`), and the executor maps the skill to its required scope | Message text is not a permission. "please book ..." did not start with "book", so the course server treated it as a search |
| Client labelled one call "reader" but sent the booker key, so the rejection path never showed | Reader key used for reader calls; the demo shows `REJECTED` | The demo now shows every outcome |
| `uv init` placeholder `main.py` | Removed | Not used |

**Hashing:** SHA-256 is fine for long random API keys (32 random bytes cannot be brute-forced). It is *not* how password storage works: passwords are low-entropy and need a slow, salted hash such as bcrypt or argon2.

Pinned: `a2a-sdk[http-server]==1.4.1` (see `uv.lock`).

## Run

```bash
uv sync
uv run generate_keys.py    # writes .env and api_keys.json locally
uv run hotel_agent.py      # terminal 1: http://127.0.0.1:9002
uv run travel_agent.py     # terminal 2

uv run test_offline.py     # generates throwaway keys in a temp folder
```

## Outcomes

| Call | Where it is decided | Result |
|---|---|---|
| No key / wrong key | Middleware (authentication) | HTTP **401** |
| Reader key, `search_hotels` | Executor (authorization) | `COMPLETED` |
| Reader key, `book_hotel` | Executor | task **REJECTED** |
| Reader key, "please book ...", `book_hotel` | Executor | task **REJECTED** (bypass blocked) |
| Any key, no `skillId` | Executor | task **REJECTED** |
| Booker key, `book_hotel` | Executor | `COMPLETED` |

The agent card at `/.well-known/agent-card.json` stays public so a client can learn which header and scopes it needs before it has a key.

Verified: `test_offline.py` 9/9 checks passed.
