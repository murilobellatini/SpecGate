#!/usr/bin/env python3
"""Keep two sub-agents off the same files: the second task goes to the agent that already works there. Claude Code hooks on the Agent tool.

Usage: wired in `.claude/settings.json` as `agent_overlap.py pre|post|stop`; Claude Code sends the event as JSON on standard input.
  pre   an agent starts: its `Files:` line overlaps a running agent -> exit 2 and name that agent, so the task goes to it with SendMessage
        (same worktree, it merges its own work); no overlap -> record it.
  post  the call returned: store the agent id next to its entry.
  stop  an agent finished: drop its entry. Entries also expire after two hours, so a missed event never blocks for long.
State: `sdd-agents.json` in the git common folder, shared by every worktree. Unreadable input never blocks.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

TTL = 2 * 3600
GRAIN = re.compile(r"(?im)^\W*files\s*:\s*(.+)$")


def files_of(prompt: str) -> set[str]:
    """Return the paths named on the `Files:` line of a brief."""
    found = GRAIN.search(prompt)
    parts = re.split(r"[,\s]+", found.group(1)) if found else []
    return {p.strip("`'\"*.;").removeprefix("./").rstrip("/") for p in parts if p.strip("`'\"*.;")}


def overlaps(a: set[str], b: set[str]) -> set[str]:
    """Return the paths of `a` that equal, contain or sit inside a path of `b`."""
    return {x for x in a if any(x == y or x.startswith(y + "/") or y.startswith(x + "/") for y in b)}


def state_file() -> Path:
    """Return the shared state file in the git common folder."""
    out = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
    return Path(out or ".") / "sdd-agents.json"


def load(path: Path, now: float) -> list[dict[str, object]]:
    """Read the entries that have not expired."""
    try:
        rows = json.loads(path.read_text())
    except (OSError, ValueError):
        return []
    return [r for r in rows if isinstance(r, dict) and now - float(r.get("ts", 0)) < TTL]


def label(entry: dict[str, object]) -> str:
    """Name an agent the way SendMessage can reach it: its id, else its name, else its description."""
    return str(entry.get("id") or entry.get("name") or entry.get("description") or "the running agent")


def pre(call: dict[str, object], path: Path, now: float) -> str:
    """Return the block message when the new agent overlaps a running one; otherwise record it and return an empty string."""
    tool = call.get("tool_input") or {}
    mine = files_of(str(tool.get("prompt", ""))) if isinstance(tool, dict) else set()  # type: ignore[union-attr]
    if not mine:
        return ""
    rows = load(path, now)
    for row in rows:
        shared = overlaps(mine, set(row.get("files", [])))  # type: ignore[arg-type]
        if shared:
            return (f"Blocked: {', '.join(sorted(shared))} is already being changed by {label(row)}. Do not start a second agent there: send this task to "
                    f"that agent with SendMessage, so both changes live in one worktree and it merges them itself.")
    rows.append({"files": sorted(mine), "name": tool.get("name"), "description": tool.get("description"), "ts": now})  # type: ignore[union-attr]
    path.write_text(json.dumps(rows))
    return ""


def post(call: dict[str, object], path: Path, now: float) -> None:
    """Store the agent id (from the tool response) on the newest entry that has none."""
    found = re.search(r"(?i)agent[_ ]?id\W+([\w-]+)", json.dumps(call.get("tool_response", "")))
    rows = load(path, now)
    free = [r for r in rows if not r.get("id")]
    if found and free:
        free[-1]["id"] = found.group(1)
        path.write_text(json.dumps(rows))


def stop(call: dict[str, object], path: Path, now: float) -> None:
    """Drop the entry of the agent that finished."""
    ident = str(call.get("agent_id", ""))
    rows = [r for r in load(path, now) if not ident or r.get("id") != ident]
    path.write_text(json.dumps(rows))


def main(argv: list[str]) -> int:
    """Run one event; exit 2 only for a blocked `pre`."""
    try:
        call = json.load(sys.stdin)
        path, now = state_file(), time.time()
        if argv[:1] == ["pre"]:
            problem = pre(call, path, now)
            if problem:
                print(problem, file=sys.stderr)
                return 2
        elif argv[:1] == ["post"]:
            post(call, path, now)
        elif argv[:1] == ["stop"]:
            stop(call, path, now)
    except (ValueError, AttributeError, OSError):
        return 0
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
