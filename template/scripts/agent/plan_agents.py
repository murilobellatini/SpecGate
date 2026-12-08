#!/usr/bin/env python3
"""Plan sub-agents before starting any: cards whose files overlap become one agent, the rest run in parallel. Works with any AI tool.

Usage: python scripts/agent/plan_agents.py                      plan from the cards in In Development (also: scripts/dev.sh agents)
       python scripts/agent/plan_agents.py "<task>: <files, comma separated>" ...     plan from tasks you name
A card with no `Files` gets them from its SPEC's `Files:` line; with no such line it is listed, and you estimate its files first:
`scripts/dev.sh board field <n> Files "a/b.py, docs/"`, then run this again. Prints one line per agent: its tasks and the files it owns.
Start exactly those agents, each with a `Files:` line in its brief. The plan is saved; the Claude Code hook `agent_overlap.py` blocks an agent outside it.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / "board"))
sys.path.insert(0, str(HERE.parents[0] / "lib"))
from agent_overlap import files_of, overlaps, state_file  # noqa: E402
from sddconfig import ROOT  # noqa: E402

Task = tuple[str, set[str]]


def parse(line: str) -> Task:
    """Split `task: a, b` into the task name and its set of paths."""
    name, _, files = line.partition(":")
    return name.strip(), {f.strip().strip("`").rstrip("/") for f in files.split(",") if f.strip()}


def group(tasks: list[Task]) -> list[tuple[list[str], set[str]]]:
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


def spec_files(issue: int, root: Path) -> set[str]:
    """Return the paths of the `Files:` line in the SPEC of this issue, or an empty set."""
    for spec in sorted((root / "specs").glob("**/SPEC-*.md")):
        text = spec.read_text()
        if f"\nissue: {issue}\n" in text:
            return files_of(text)
    return set()


def card_tasks(cards: list[dict], root: Path) -> tuple[list[Task], list[str], dict[int, str]]:
    """Turn In Development cards into tasks. Return (tasks, cards with no files, files to write back from a SPEC)."""
    tasks, empty, fill = [], [], {}
    for card in cards:
        number, title = card["number"], card["title"]
        files = files_of("Files: " + str(card.get("files", "") or ""))
        if not files and (files := spec_files(number, root)):
            fill[number] = ", ".join(sorted(files))
        if files:
            tasks.append((f"#{number} {title}", files))
        else:
            empty.append(f"#{number} {title}")
    return tasks, empty, fill


def board_cards() -> list[dict]:
    """Read the cards in In Development from the cached board."""
    from boardcache import item_list  # noqa: PLC0415

    rows = item_list()["items"]
    return [{"number": i["content"]["number"], "title": i["content"].get("title", ""), "files": i.get("files", "")} for i in rows if i.get("status") == "In Development"]


def main(argv: list[str]) -> int:
    """Print the plan and save it; exit 1 when a card still needs its files estimated."""
    if argv:
        tasks = [parse(line) for line in argv]
    else:
        tasks, empty, fill = card_tasks(board_cards(), ROOT)
        from fields import set_field  # noqa: PLC0415

        for number, value in fill.items():
            print(f"#{number}: Files taken from its SPEC: {value}")
            set_field(number, "Files", value)
        if empty:
            print("Estimate the files first, then run this again:\n  " + "\n  ".join(f'{c}: scripts/dev.sh board field {c.split()[0][1:]} Files "a/b.py, docs/"' for c in empty))
            return 1
    if not tasks:
        print("plan: no task, nothing to start")
        return 0
    agents = group(tasks)
    state_file("sdd-plan.json").write_text(json.dumps([{"names": n, "files": sorted(f), "ts": time.time()} for n, f in agents]))
    for names, files in agents:
        print(f"one agent: {' + '.join(names)}  |  Files: {', '.join(sorted(files))}")
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
