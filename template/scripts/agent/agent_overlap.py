#!/usr/bin/env python3
"""Keep two sub-agents off the same files: the second task goes to the agent that already works there. Claude Code hooks on the Agent tool.

Usage: wired in `.claude/settings.json` as `agent_overlap.py pre|post|stop`; Claude Code sends the event as JSON on standard input.
  pre   an agent starts: its `Files:` must sit inside a group of the plan (`dev.sh agents`), else exit 2 and ask for the plan. Its files overlap
        a running agent -> exit 2 and name that agent, so the task goes to it with SendMessage (same worktree, it merges its own work); else record it.
  post  the call returned: store the agent id next to its entry.
  stop  an agent finished: drop its entry. Entries also expire after two hours, so a missed event never blocks for long.
State: `sdd-agents.json` and `sdd-plan.json` in the git common folder, shared by every worktree. Unreadable input never blocks.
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
    cleaned = (p.strip("`'\"*;").rstrip(".").removeprefix("./").rstrip("/") for p in parts)
    return {p for p in cleaned if p}


def overlaps(a: set[str], b: set[str]) -> set[str]:
    """Return the paths of `a` that equal, contain or sit inside a path of `b`."""
    return {x for x in a if any(x == y or x.startswith(y + "/") or y.startswith(x + "/") for y in b)}


def state_file(name: str = "sdd-agents.json") -> Path:
    """Return a shared state file in the git common folder."""
    out = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
    return Path(out or ".") / name


def load(path: Path, now: float) -> list[dict[str, object]]:
    """Read the entries that have not expired."""
    try:
        rows = json.loads(path.read_text())
    except (OSError, ValueError):
        return []
    return [r for r in rows if isinstance(r, dict) and now - float(r.get("ts", 0)) < TTL]


def load_plan(now: float) -> list[set[str]]:
    """Read the file groups of the plan, empty when there is none or it expired."""
    return [set(r.get("files", [])) for r in load(state_file("sdd-plan.json"), now)]  # type: ignore[arg-type]


def label(entry: dict[str, object]) -> str:
    """Name an agent the way SendMessage can reach it: its id, else its name, else its description."""
    return str(entry.get("id") or entry.get("name") or entry.get("description") or "the running agent")


def unplanned(mine: set[str], plan: list[set[str]]) -> str:
    """Return the block message when these files are not inside one group of the plan; otherwise an empty string."""
    if not plan:
        return "Blocked: no agent plan. Run `scripts/dev.sh agents \"task: files\" ...` first: it groups tasks that share files into one agent."
    if not any(mine <= group or not (mine - overlaps(mine, group)) for group in plan):
        return ("Blocked: these files are not one group of the plan. Run `scripts/dev.sh agents` with this task, and start one agent per group "
                "with that group's `Files:` line.")
    return ""


def pre(call: dict[str, object], path: Path, now: float, plan: list[set[str]]) -> str:
    """Return the block message for a new agent (not in the plan, or overlapping a running one); otherwise record it and return an empty string."""
    tool = call.get("tool_input") or {}
    mine = files_of(str(tool.get("prompt", ""))) if isinstance(tool, dict) else set()  # type: ignore[union-attr]
    if not mine:
        return ""
    if problem := unplanned(mine, plan):
        return problem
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
            problem = pre(call, path, now, load_plan(now))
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
