#!/usr/bin/env python3
"""Ask where code and data may go before onboarding creates or sends anything. Safe default: a company repo.

Usage: python scripts/setup/data_check.py [--data company|open] [--yes]     only show the plan and ask (onboard.py runs it first)
The host comes from the `origin` remote: github.com, NAME.ghe.com (GitHub Enterprise Cloud) or your own server.
A ghe.com or own server is always company. company: every gh call goes to the repo's host, no public board copy,
no kit feedback to the public SpecGate repo. open: the public board is copied and kit feedback is allowed.
No terminal (an AI agent): pass --data and --yes after the owner said yes, else it stops. Saved as SDD_DATA_MODE and SDD_GH_HOST.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import DATA_MODE, ROOT  # noqa: E402

Mode = Literal["company", "open"]
Kind = Literal["public", "enterprise-cloud", "server"]
PUBLIC_HOST = "github.com"
KIND_TEXT = {"public": "github.com", "enterprise-cloud": "GitHub Enterprise Cloud", "server": "your own GitHub server"}


@dataclass(frozen=True)
class Choice:
    """The confirmed answer: where the repo lives and how much may leave it."""

    host: str
    mode: Mode


def remote_host(root: Path = ROOT) -> str:
    """Return the host of the `origin` remote (https, ssh or scp form), or github.com when there is none."""
    done = subprocess.run(["git", "remote", "get-url", "origin"], cwd=root, capture_output=True, text=True)
    url = done.stdout.strip() if done.returncode == 0 else ""
    found = re.match(r"^(?:[a-z+]+://)?(?:[^@/]+@)?([^:/]+)", url)
    return found.group(1).lower() if url and found else PUBLIC_HOST


def host_kind(host: str) -> Kind:
    """Name the kind of host: github.com, GitHub Enterprise Cloud (*.ghe.com) or an own server."""
    if host == PUBLIC_HOST:
        return "public"
    return "enterprise-cloud" if host.endswith(".ghe.com") else "server"


def plan(host: str, mode: Mode) -> str:
    """Return what SpecGate sends where, and what needs the company's approval, in plain words."""
    lines = [
        f"SpecGate sends data only to {host}: board, issues, labels, pull requests, checks.",
        "Ask your company before you use these:" if mode == "company" else "Good to know:",
        "  - your AI tool: it reads your code and sends it to its provider",
        f"  - GitHub Actions and the secret BOARD_TOKEN: they run and live on {host}",
        "  - downloads from github.com: the kit and its updates, nothing of yours is sent (or use a mirror: SPECGATE_SRC)",
        "  - outside links in the docs (marked ↗): opened only when someone clicks",
    ]
    if mode == "company":
        lines.append("Company mode: no public board copy, no kit feedback to the public SpecGate repo, nothing made public.")
    else:
        lines.append("Open mode: the public kit board is copied, and `board report` may post kit feedback to the public SpecGate repo.")
    return "\n".join(lines)


def flag(argv: list[str], name: str) -> str:
    """Return the value after a flag, or an empty string."""
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else ""


def pick_mode(argv: list[str], kind: Kind, interactive: bool, ask: Callable[[str], str]) -> Mode:
    """Company or open: a company host is always company; else the --data flag, else the question (Enter = company)."""
    given = flag(argv, "--data")
    if given and given not in ("company", "open"):
        sys.exit(f"--data must be company or open, got: {given}")
    if kind != "public":
        if given == "open":
            print("note: a repo on a company host stays in company mode")
        return "company"
    if given:
        return "company" if given == "company" else "open"
    if not interactive:
        return "company"
    answer = ask("  Company or confidential repo? [Y/n] ").strip().lower()
    return "open" if answer in ("n", "no") else "company"


def confirm(argv: list[str], interactive: bool | None = None, ask: Callable[[str], str] = input, root: Path = ROOT) -> Choice:
    """Show the host and the plan, and return the choice only after a clear yes; otherwise stop with nothing done."""
    tty = sys.stdin.isatty() and sys.stdout.isatty() if interactive is None else interactive
    host = remote_host(root)
    kind = host_kind(host)
    if DATA_MODE in ("company", "open") and "--data" not in argv:
        print(f"Data mode: {DATA_MODE} on {host} (from .sdd/config.env)")
        return Choice(host, "company" if DATA_MODE == "company" or kind != "public" else "open")
    print(f"Where your code and data go\n  Your repo lives on {host} ({KIND_TEXT[kind]}).")
    mode = pick_mode(argv, kind, tty, ask)
    print("\n" + plan(host, mode) + "\n")
    if "--yes" in argv:
        return Choice(host, mode)
    if not tty:
        hint = " (or --data open --yes for a personal or open source repo)" if kind == "public" else ""
        sys.exit(f"Stopped, nothing was created or sent. Ask the owner, then run again with --data {mode} --yes{hint}")
    if ask("Go ahead? Type yes: ").strip().lower() not in ("y", "yes"):
        sys.exit("Stopped, nothing was created or sent.")
    return Choice(host, mode)


def save(choice: Choice, root: Path = ROOT) -> None:
    """Write SDD_DATA_MODE and SDD_GH_HOST into .sdd/config.env (replace or append)."""
    config = root / ".sdd" / "config.env"
    text = config.read_text()
    for key, value in (("SDD_DATA_MODE", choice.mode), ("SDD_GH_HOST", choice.host)):
        line = f"{key}={value}"
        text = re.sub(rf"(?m)^{key}=.*$", line, text) if re.search(rf"(?m)^{key}=", text) else text.rstrip("\n") + f"\n{line}\n"
    config.write_text(text)


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    print(confirm(sys.argv[1:]))
