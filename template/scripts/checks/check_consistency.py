#!/usr/bin/env python3
"""The kit agrees with itself: docs, help text and files describe what the code really has.

Usage: python scripts/checks/check_consistency.py [--root DIR]
Rules: (1) every command `scripts/dev.sh` dispatches is in its help, and every help row names a real command;
(2) every `scripts/...` path written in AGENTS.md, CONSTITUTION.md and the docs exists; (3) a number of skills written in the docs
(`13 skills`) equals the skills folders; (4) the AGENTS workflow steps are numbered 1..N; (5) every script in scripts/checks is named in the constitution or in dev.sh.
Exit 1 with one line per mismatch, so a fixed inconsistency stays fixed.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PATH = re.compile(r"`(scripts/[\w./-]+\.(?:py|sh))`")
SKILLS = re.compile(r"\b(\d+) skills\b")


def dev_commands(text: str) -> tuple[set[str], set[str]]:
    """Return (commands dispatched by the case at the bottom of dev.sh, first words of the help rows)."""
    tail = text.split('case "$cmd" in', 1)[-1]
    dispatched = {m.group(1) for m in re.finditer(r"^\s+([a-z][\w-]*)\)", tail, re.M)}
    helped = {m.group(1) for m in re.finditer(r'row "([a-z][\w-]*)', text)}
    return dispatched, helped


def problems(root: Path) -> list[str]:
    """Return one message per mismatch under root."""
    found: list[str] = []
    dev = root / "scripts" / "dev.sh"
    if dev.exists():
        dispatched, helped = dev_commands(dev.read_text())
        quiet = {"help", "python"}
        found += [f"dev.sh: command '{c}' works but is not in the help" for c in sorted(dispatched - helped - quiet)]
        found += [f"dev.sh: help row '{c}' has no command" for c in sorted(helped - dispatched)]
        helptext = " ".join(re.findall(r'row "([^"]+)"', dev.read_text()))
        board = dev.read_text().split("board() {", 1)[-1].split("\n}", 1)[0]
        found += [f"dev.sh: 'board {s}' works but is not in the help" for s in re.findall(r"^\s+([a-z]+)\)", board, re.M) if f"board {s}" not in helptext and s not in helptext]
    docs = [p for p in [root / "AGENTS.md", root / "AGENTS.md.jinja", root / "CONSTITUTION.md", *sorted((root / "docs").glob("*.md*"))] if p.exists()]
    home = root / "template" / ".claude" / "skills"  # SpecGate itself: the skills it ships live in template/
    home = home if home.exists() else root / ".claude" / "skills"
    skills = len([p for p in home.glob("*") if p.is_dir()]) if home.exists() else 0
    names = sorted(p.name for p in home.glob("*") if p.is_dir()) if home.exists() else []
    for name in names:  # one job per skill: each one points to its neighbours, which must exist
        body = next(home.joinpath(name).glob("SKILL.md*")).read_text()
        see = body.split("## See also", 1)[-1] if "## See also" in body else ""
        linked = set(re.findall(r"`([a-z][a-z-]+)`", see))
        if not see:
            found.append(f"skill {name}: no `## See also` line naming its neighbours")
        found += [f"skill {name}: See also names `{x}`, which is not a skill" for x in sorted(linked - set(names)) if x != name]
    page = root / "docs" / "skills.md"
    if names and page.exists():
        listed = re.findall(r"^\| ([a-z-]+) \|", page.read_text(), re.M)
        found += [f"docs/skills.md: skill {n} is listed {listed.count(n)} times, it needs exactly one row" for n in names if listed.count(n) != 1]
    for doc in docs:
        text = doc.read_text()
        found += [f"{doc.name}: `{p}` does not exist" for p in sorted(set(PATH.findall(text))) if not (root / p).exists() and not (root / "template" / p).exists()]
        found += [f"{doc.name}: says {n} skills but there are {skills}" for n in SKILLS.findall(text) if skills and int(n) != skills]
    agents = root / "AGENTS.md.jinja" if (root / "AGENTS.md.jinja").exists() else root / "AGENTS.md"
    if agents.exists():
        numbers = [int(m) for m in re.findall(r"(?m)^(\d+)\. ", agents.read_text().split("## Gates")[0])]
        found += [f"{agents.name}: the workflow steps are numbered {numbers}, they must run 1..{len(numbers)}"] if numbers != list(range(1, len(numbers) + 1)) else []
    named = " ".join(p.read_text() for p in docs) + (dev.read_text() if dev.exists() else "")
    checks = root / "scripts" / "checks"
    found += [f"scripts/checks/{p.name} is not named in the constitution, docs or dev.sh" for p in sorted(checks.glob("check_*.py")) if p.name not in named and p.stem not in named] if checks.exists() else []
    return found


def main(argv: list[str]) -> int:
    """Print the mismatches and return 1 when there are any."""
    root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else Path.cwd()
    found = problems(root)
    for message in found:
        print(f"consistency: {message}")
    print(f"consistency: {'failed, ' + str(len(found)) if found else 'ok'}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
