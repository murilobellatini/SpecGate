"""Project settings every script shares: owner, repo, board number. Read from .sdd/config.env; an env var of the same name wins."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path.cwd() if (Path.cwd() / ".sdd" / "config.env").exists() else Path(__file__).resolve().parents[2]


def load() -> dict[str, str]:
    """Return the KEY=value lines of .sdd/config.env, overridden by the environment."""
    values: dict[str, str] = {}
    path = ROOT / ".sdd" / "config.env"
    for line in path.read_text().splitlines() if path.exists() else []:
        key, sep, value = line.partition("=")
        if sep and not line.lstrip().startswith("#"):
            values[key.strip()] = value.strip().strip('"')
    values.update({k: v for k, v in os.environ.items() if k.startswith("SDD_")})
    return values


_CFG = load()
OWNER = _CFG.get("SDD_OWNER", "")
REPO_NAME = _CFG.get("SDD_REPO", "")
REPO = f"{OWNER}/{REPO_NAME}"
PROJECT = int(_CFG.get("SDD_PROJECT_NUMBER", "1"))
# Gone since 0.35.1 (the board is always built by code); read only so onboarding can say a set value is ignored.
TEMPLATE_BOARD = _CFG.get("SDD_TEMPLATE_BOARD", "")
PROJECT_TITLE = _CFG.get("SDD_PROJECT_TITLE", "Delivery Tracker")
# chat: the agent moves cards after the owner says yes in chat. manual: only the owner moves them. off: no approval check.
EFFORT_FROM = int(_CFG.get("SDD_EFFORT_FROM", "0"))
RELEASES_FROM = _CFG.get("SDD_RELEASES_FROM", "0.0.0")  # releases older than this are not checked (a repo adopting the kit)
TRACK_FROM = _CFG.get("SDD_TRACK_FROM", "")  # commits up to this one need no issue (a repo adopting the kit)
CODE_DIRS = tuple(_CFG.get("SDD_CODE_DIRS", "src tests").split())
CODE_SKIP = tuple(_CFG.get("SDD_CODE_SKIP", "tests/sdd").split())  # kit-owned folders the code checks leave alone
LOGIC_DIRS = tuple(_CFG.get("SDD_LOGIC_DIRS", "src").split())  # folders whose code changes need a sequence diagram in the SPEC
LANGUAGE = _CFG.get("SDD_LANGUAGE", "python")
GATE_MODE = _CFG.get("SDD_GATE_MODE", "chat")
# manual mode: GitHub logins of agents or bots that must never be the one who moved a card (comma separated, optional).
AGENT_LOGINS = [a.strip() for a in _CFG.get("SDD_AGENT_LOGINS", "").split(",") if a.strip()]
# company: nothing goes to public SpecGate (no board copy, no kit feedback). open: both allowed. Empty: not asked yet, treated as company.
DATA_MODE = _CFG.get("SDD_DATA_MODE", "")
# The repo's git host; gh calls go there, links point there. Onboarding fills it from the origin remote.
GH_HOST = _CFG.get("SDD_GH_HOST", "") or "github.com"
WEB = f"https://{GH_HOST}"
if GH_HOST != "github.com":
    os.environ["GH_HOST"] = GH_HOST  # gh and every script it starts talk to the company host, never github.com
# false: no workflow files exist, so hooks and dev.sh run the gates, the merge queue and the release locally.
GITHUB_ACTIONS = _CFG.get("SDD_GITHUB_ACTIONS", "true").lower() != "false"
