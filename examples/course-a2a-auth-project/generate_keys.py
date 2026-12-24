"""Create demo API keys locally. Nothing secret is committed.

Writes:
  api_keys.json  SHA-256 hashes -> client name + scopes (safe to store, gitignored anyway)
  .env           the plaintext demo keys, read by travel_agent.py (gitignored)

SHA-256 is fine here because the keys are long random tokens (32 bytes), so they
cannot be brute-forced. Passwords are low-entropy and must use a slow, salted
hash such as bcrypt or argon2 instead.
"""

import hashlib
import json
import secrets
from pathlib import Path

HERE = Path(__file__).parent


def main() -> None:
    reader = secrets.token_urlsafe(32)
    booker = secrets.token_urlsafe(32)
    entries = {
        hashlib.sha256(reader.encode()).hexdigest(): {"client": "travel-reader", "scopes": ["hotels:search"]},
        hashlib.sha256(booker.encode()).hexdigest(): {"client": "travel-booker", "scopes": ["hotels:search", "hotels:book"]},
    }
    (HERE / "api_keys.json").write_text(json.dumps(entries, indent=2) + "\n")
    (HERE / ".env").write_text(f"HOTEL_READER_KEY={reader}\nHOTEL_BOOKER_KEY={booker}\n")
    print("Wrote api_keys.json (hashes) and .env (demo keys). Both are gitignored.")


if __name__ == "__main__":
    main()
