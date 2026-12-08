#!/usr/bin/env python3
"""Plan sub-agents before starting any: tasks whose files overlap become one agent, the rest run in parallel.

Usage: python scripts/agent/plan_agents.py "<task>: <files, comma separated>" ["<task>: <files>" ...]       (also: scripts/dev.sh agents ...)
Prints one line per agent: the tasks it takes and the files it owns. Start exactly those agents, each with a `Files:` line in its brief.
The plan is saved, and the hook `agent_overlap.py` blocks an agent whose files are not one group of it. Its own check also catches an overlap with a running agent.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent_overlap import overlaps, state_file  # noqa: E402


def parse(line: str) -> tuple[str, set[str]]:
    """Split `task: a, b` into the task name and its set of paths."""
    name, _, files = line.partition(":")
    return name.strip(), {f.strip().strip("`").rstrip("/") for f in files.split(",") if f.strip()}


def group(tasks: list[tuple[str, set[str]]]) -> list[tuple[list[str], set[str]]]:
    """Merge tasks that share a path, directly or through another task; return (task names, files) per agent."""
    agents: list[tuple[list[str], set[str]]] = []
    for name, files in tasks:
        names, owned = [name], set(files)
        rest = []
        for other_names, other_files in agents:
            if overlaps(owned, other_files):
                names, owned = other_names + names, owned | other_files
            else:
                rest.append((other_names, other_files))
        agents = [*rest, (names, owned)]
    return agents


def main(argv: list[str]) -> int:
    """Print the plan; exit 1 when no task was given."""
    if not argv:
        print(__doc__)
        return 1
    agents = group([parse(line) for line in argv])
    state_file("sdd-plan.json").write_text(json.dumps([{"names": n, "files": sorted(f), "ts": time.time()} for n, f in agents]))
    for names, files in agents:
        print(f"one agent: {' + '.join(names)}  |  Files: {', '.join(sorted(files))}")
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
