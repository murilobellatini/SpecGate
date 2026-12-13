#!/usr/bin/env python3
"""Ask where code and data may go before onboarding creates or sends anything. Safe default: a company repo.

Usage: python scripts/setup/data_check.py [--data company|open] [--yes]     only show the plan and ask (onboard.py runs it first)
The host comes from the `origin` remote: github.com, NAME.ghe.com (GitHub Enterprise Cloud) or your own server.
A ghe.com or own server is always company. company: every gh call goes to the repo's host, no kit feedback to the
public SpecGate repo. open: kit feedback is allowed. The board is always built by code, never copied.
No terminal (an AI agent): pass --data and --yes after the owner said yes, else it stops. Saved as SDD_DATA_MODE and SDD_GH_HOST.
Company data on github.com: one public lookup (api.github.com/users/OWNER) tells a personal account from an organisation.
A personal account, or an organisation the user says is not the company's, stops with numbered steps to the company GitHub.
"""

from __future__ import annotations

import json
import re
import subprocess
import urllib.request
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
OwnerType = Literal["User", "Organization", ""]
LOOKUP = "https://api.github.com/users/{owner}"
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


@dataclass(frozen=True)
class RepoPath:
    """Owner and name of the repo, from the `origin` remote; empty when there is none."""

    owner: str
    repo: str


def remote_path(root: Path = ROOT) -> RepoPath:
    """Return the owner and repo name from the `origin` remote, or empty ones when there is none."""
    done = subprocess.run(["git", "remote", "get-url", "origin"], cwd=root, capture_output=True, text=True)
    found = re.search(r"[:/]([^/:]+)/([^/]+?)(?:\.git)?/?$", done.stdout.strip()) if done.returncode == 0 else None
    return RepoPath(found.group(1), found.group(2)) if found else RepoPath("", "")


def owner_type(owner: str) -> OwnerType:
    """Ask github.com, unauthenticated, whether the owner is a personal account or an organisation; "" when unknown."""
    try:
        with urllib.request.urlopen(LOOKUP.format(owner=owner), timeout=5) as reply:  # noqa: S310 (fixed https URL)
            kind = json.load(reply).get("type", "")
    except (OSError, ValueError):
        return ""
    return kind if kind in ("User", "Organization") else ""


def guide(owner: str, repo: str, company: str, pushed: bool | None) -> str:
    """Return the numbered steps that move a company repo from github.com to the company GitHub, values filled in."""
    host = company or "<your company GitHub>"
    delete = f"gh repo delete {owner}/{repo}"
    steps = [
        f"Create an empty repo {repo} on {host}",
        f"git remote set-url origin https://{host}/YOUR-ORG/{repo}.git",
        f"gh auth login --hostname {host}",
        "git push -u origin --all",
    ]
    if pushed is None:
        steps.append(f"If you pushed it already: {delete}")
    elif pushed:
        steps.append(f"{delete}     (you pushed it already: delete the personal copy)")
    steps.append("Run the installer again")
    head = f"Company data belongs on your company GitHub, not on github.com/{owner}. Nothing was created or sent."
    return "\n".join([head] + [f"  {i}. {s}" for i, s in enumerate(steps, 1)])


def check_home(root: Path, interactive: bool, ask: Callable[[str], str], lookup: Callable[[str], OwnerType]) -> None:
    """Company data on github.com: go on only for an organisation that is the company's; else stop with the steps."""
    found = remote_path(root)
    owner, repo = found.owner, found.repo
    if not owner:
        return
    kind = lookup(owner)
    what = {"Organization": "an organisation", "User": "a personal account", "": "not known"}[kind]
    print(f"  github.com/{owner} is {what} (one public lookup: api.github.com/users/{owner}).")
    if kind == "Organization" and not interactive:
        print(f"  Taken as your company's organisation: {owner}.")
        return
    if kind != "User" and interactive and ask(f"  Is {owner} your company's GitHub? [y/N] ").strip().lower() in ("y", "yes"):
        return
    pushed = ask("  Did you push this repo to github.com already? [y/N] ").strip().lower() in ("y", "yes") if interactive else None
    company = ask("  Your company GitHub address (Enter if unknown): ").strip() if interactive else ""
    sys.exit(guide(owner, repo, company, pushed))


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
        lines.append("Company mode: no kit feedback to the public SpecGate repo, nothing made public.")
    else:
        lines.append("Open mode: `board report` may post kit feedback to the public SpecGate repo.")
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


def confirm(
    argv: list[str], interactive: bool | None = None, ask: Callable[[str], str] = input, root: Path = ROOT, lookup: Callable[[str], OwnerType] | None = None
) -> Choice:
    """Show the host and the plan, and return the choice only after a clear yes; otherwise stop with nothing done."""
    tty = sys.stdin.isatty() and sys.stdout.isatty() if interactive is None else interactive
    host = remote_host(root)
    kind = host_kind(host)
    if DATA_MODE in ("company", "open") and "--data" not in argv:
        print(f"Data mode: {DATA_MODE} on {host} (from .sdd/config.env)")
        return Choice(host, "company" if DATA_MODE == "company" or kind != "public" else "open")
    print(f"Where your code and data go\n  Your repo lives on {host} ({KIND_TEXT[kind]}).")
    mode = pick_mode(argv, kind, tty, ask)
    if not tty and "--yes" not in argv:
        hint = " (or --data open --yes for a personal or open source repo)" if kind == "public" else ""
        sys.exit(f"Stopped, nothing was created or sent. Ask the owner, then run again with --data {mode} --yes{hint}")
    if kind == "public" and mode == "company":
        check_home(root, tty, ask, lookup or owner_type)
    print("\n" + plan(host, mode) + "\n")
    if "--yes" in argv:
        return Choice(host, mode)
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
