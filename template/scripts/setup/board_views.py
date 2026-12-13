#!/usr/bin/env python3
"""Build the board's two views by API: Backlog (table) and Board (columns by Status), then delete the default View 1.

Usage: python scripts/setup/board_views.py [--project N]     onboarding runs it; safe to run again (views that exist stay)
Uses the REST views endpoint (github.com, GitHub Enterprise Cloud, GitHub Enterprise Server 3.20 and newer).
Where it is missing, it prints four steps to add the views by hand. The API does not keep the column order inside a view.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import OWNER, PROJECT, WEB  # noqa: E402

BACKLOG_FIELDS = ("Title", "Status", "Package", "Priority", "Skipped", "Waiting on", "Created", "Updated")
BOARD_FIELDS = ("Title", "Priority", "Skipped", "Waiting on")
DEFAULT_VIEW = "View 1"
READ = """query($o:String!,$n:Int!){repositoryOwner(login:$o){... on ProjectV2Owner{projectV2(number:$n){
  views(first:20){nodes{id name}}}}}}"""
DELETE = "mutation($v:ID!){deleteProjectV2View(input:{viewId:$v}){projectV2View{id}}}"


@dataclass(frozen=True)
class View:
    """A view of the board: its node id and name."""

    id: str
    name: str


Gh = Callable[..., str]


def run_gh(*args: str, body: dict | None = None) -> str:
    """Run gh (with a JSON body on stdin when given) and return stdout; a failure raises RuntimeError."""
    done = subprocess.run(["gh", *args], input=json.dumps(body) if body is not None else None, capture_output=True, text=True)
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or done.stdout.strip() or "gh failed")
    return done.stdout


def owner_path(owner: str, gh: Gh = run_gh) -> str:
    """Return the REST path of the board's owner: orgs/NAME for an organisation, users/NAME for a person."""
    kind = json.loads(gh("api", f"users/{owner}") or "{}").get("type", "User")
    return f"orgs/{owner}" if kind == "Organization" else f"users/{owner}"


def views(owner: str, number: int, gh: Gh = run_gh) -> list[View]:
    """Return the views the board has now."""
    body = {"query": READ, "variables": {"o": owner, "n": number}}
    data = json.loads(gh("api", "graphql", "--input", "-", body=body) or "{}")
    nodes = (((data.get("data") or {}).get("repositoryOwner") or {}).get("projectV2") or {}).get("views", {}).get("nodes", [])
    return [View(n["id"], n["name"]) for n in nodes if n]


def field_ids(path: str, number: int, gh: Gh = run_gh) -> dict[str, int]:
    """Return the board's field names and their REST ids."""
    return {f["name"]: f["id"] for f in json.loads(gh("api", f"{path}/projectsV2/{number}/fields?per_page=50") or "[]")}


def view_bodies(ids: dict[str, int]) -> list[dict]:
    """Return the REST bodies of the Backlog and Board views, with the fields the board has."""
    status, priority = ids.get("Status"), ids.get("Priority")
    backlog = {"name": "Backlog", "layout": "table", "visible_fields": [ids[n] for n in BACKLOG_FIELDS if n in ids]}
    if status and priority:
        backlog.update(sort_by=[[priority, "asc"]], group_by=[status])
    board = {"name": "Board", "layout": "board", "visible_fields": [ids[n] for n in BOARD_FIELDS if n in ids]}
    if status:
        board["vertical_group_by"] = [status]
    return [backlog, board]


def create_missing(path: str, number: int, have: dict[str, View], gh: Gh = run_gh) -> list[str]:
    """Post the Backlog and Board views the board lacks; return what was created."""
    bodies = [b for b in view_bodies(field_ids(path, number, gh)) if b["name"] not in have]
    for body in bodies:
        gh("api", "-X", "POST", f"{path}/projectsV2/{number}/views", "--input", "-", body=body)
    return [f"view created: {b['name']}" for b in bodies]


def manual_steps(owner_web: str, number: int) -> str:
    """Return the four steps that add the views by hand, for a host without the views API."""
    return "\n".join(
        [
            "note: this GitHub has no API for views, add them by hand (1 minute):",
            f"  1. Open the board: {owner_web}/projects/{number}",
            f"  2. Rename {DEFAULT_VIEW} to Backlog",
            "  3. Add a view Board, layout Board",
            "  4. In Board, set Column by: Status",
        ]
    )


def build(owner: str = OWNER, number: int = PROJECT, gh: Gh = run_gh, web: str = WEB) -> list[str]:
    """Create the views that are missing and delete View 1; return what was done, or the manual steps on failure."""
    path = f"users/{owner}"
    try:
        path = owner_path(owner, gh)
        have = {v.name: v for v in views(owner, number, gh)}
        done = create_missing(path, number, have, gh)
    except (RuntimeError, ValueError, KeyError, TypeError) as error:
        return [f"views not built ({str(error)[:80]})", manual_steps(f"{web}/{path}", number)]
    if DEFAULT_VIEW in have:
        done.append(delete_default(have[DEFAULT_VIEW], gh))
    return done


def delete_default(view: View, gh: Gh = run_gh) -> str:
    """Delete the default View 1; where the API cannot, say to delete it by hand."""
    try:
        gh("api", "graphql", "--input", "-", body={"query": DELETE, "variables": {"v": view.id}})
    except RuntimeError:
        return f"note: delete {DEFAULT_VIEW} by hand (view menu, Delete view): this GitHub cannot do it by API"
    return f"view deleted: {DEFAULT_VIEW}"


def main(argv: list[str]) -> int:
    """Build the views of the configured board and print what happened."""
    number = int(argv[argv.index("--project") + 1]) if "--project" in argv else PROJECT
    for line in build(OWNER, number):
        print(line)
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
