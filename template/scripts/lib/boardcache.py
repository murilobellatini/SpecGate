"""One shared, cached read of the board, and a wait when GitHub says the limit is reached.

Every script reads the board through `item_list()`: the answer is kept for 60 seconds, so a command and the
scripts it starts make one call, not five. Writes call `forget()` so the next read is fresh.
`run_gh()` waits for the reset and tries again instead of failing (docs: FAQ, rate limits).
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import time
from pathlib import Path

from sddconfig import OWNER, PROJECT

TTL = 60  # seconds a board read stays fresh
LIMIT_WORDS = ("rate limit", "unknown owner type", "secondary rate")
WAITS = 3  # how many resets to wait for before giving up
CACHE = Path(tempfile.gettempdir()) / f"sdd-board-{OWNER}-{PROJECT}.json"  # name stem for the cached reads


def limited(text: str) -> bool:
    """Say whether gh's error text means the rate limit was reached."""
    return any(word in text.lower() for word in LIMIT_WORDS)


def seconds_to_reset(now: float | None = None) -> int:
    """Return the seconds until the GraphQL limit resets (at least 60, 300 when unknown)."""
    done = subprocess.run(
        ["gh", "api", "rate_limit", "--jq", ".resources.graphql.reset"], capture_output=True, text=True
    )
    try:
        return max(60, int(done.stdout.strip()) - int(now or time.time()) + 5)
    except ValueError:
        return 300


def run_gh(*args: str) -> str:
    """Run gh; on the rate limit say so, wait for the reset and retry, up to WAITS times."""
    for attempt in range(WAITS + 1):
        done = subprocess.run(["gh", *args], capture_output=True, text=True)
        if done.returncode == 0:
            return done.stdout
        if not limited(done.stderr) or attempt == WAITS:
            raise RuntimeError(done.stderr.strip())
        wait = seconds_to_reset()
        print(f"GitHub limit reached: waiting {wait // 60} min, then trying again", flush=True)
        time.sleep(wait)
    raise RuntimeError("unreachable")


def cached(name: str, ttl: int, *args: str) -> dict:
    """Return the JSON gh prints for `args`, kept in a file named `name` for `ttl` seconds."""
    path = CACHE.with_name(f"{CACHE.stem}-{name}.json")
    if path.exists() and time.time() - path.stat().st_mtime < ttl:
        return json.loads(path.read_text())
    raw = run_gh(*args)
    path.write_text(raw)
    return json.loads(raw)


def item_list() -> dict:
    """Return the board items, fresh for TTL seconds."""
    return cached("items", TTL, "project", "item-list", str(PROJECT), "--owner", OWNER, "--format", "json", "--limit", "200")


def field_list() -> dict:
    """Return the board fields; they rarely change, so they stay fresh for 10 minutes."""
    return cached("fields", 600, "project", "field-list", str(PROJECT), "--owner", OWNER, "--format", "json")


def project_id() -> str:
    """Return the board's node id (never changes, kept for 10 minutes)."""
    return str(cached("view", 600, "project", "view", str(PROJECT), "--owner", OWNER, "--format", "json")["id"])


def forget() -> None:
    """Drop the cached board items after a write, so the next read sees the change."""
    CACHE.with_name(f"{CACHE.stem}-items.json").unlink(missing_ok=True)
