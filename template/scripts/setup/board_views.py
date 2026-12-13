#!/usr/bin/env python3
"""Build the board's views by API, exactly as scripts/setup/board_spec.py defines them, then delete the default View 1.

Usage: python scripts/setup/board_views.py [--project N]     onboarding runs it; safe to run again (views that exist stay)
Uses the REST views endpoint (github.com, GitHub Enterprise Cloud, GitHub Enterprise Server 3.20 and newer).
Where it is missing, it prints four steps to add the views by hand. On a board made in this run it also matches the
workflows where the API allows (it can delete a workflow, not turn one on or off). The API cannot order a view's fields.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sddconfig import OWNER, PROJECT, WEB  # noqa: E402
import board_spec  # noqa: E402

DEFAULT_VIEW = "View 1"
READ = """query($o:String!,$n:Int!){repositoryOwner(login:$o){... on ProjectV2Owner{projectV2(number:$n){
  views(first:20){nodes{id name}} fields(first:60){nodes{... on ProjectV2FieldCommon{id databaseId name}}}
  workflows(first:30){nodes{id name enabled}}}}}}"""
DELETE = "mutation($v:ID!){deleteProjectV2View(input:{viewId:$v}){projectV2View{id}}}"
SHOW = "mutation($v:ID!,$f:[ID!]!){updateProjectV2View(input:{viewId:$v,configuration:{visibleFieldIds:$f}}){projectV2View{id}}}"
REST_HIDDEN = ("Created", "Updated")  # the REST views call refuses these as visible fields (tested): added by GraphQL after
DELETE_WORKFLOW = "mutation($w:ID!){deleteProjectV2Workflow(input:{workflowId:$w}){deletedWorkflowId}}"


@dataclass(frozen=True)
class View:
    """A view of the board: its node id and name."""

    id: str
    name: str


@dataclass(frozen=True)
class Workflow:
    """A built-in automation of the board."""

    id: str
    name: str
    enabled: bool


@dataclass(frozen=True)
class Board:
    """What the board has now: views by name, field ids (REST) and node ids (GraphQL) by name, workflows."""

    views: dict[str, View]
    field_ids: dict[str, int]
    workflows: tuple[Workflow, ...]
    node_ids: dict[str, str]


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


def read_board(owner: str, number: int, gh: Gh = run_gh) -> Board:
    """Read the board's views, field ids and workflows with one GraphQL call."""
    data = json.loads(gh("api", "graphql", "--input", "-", body={"query": READ, "variables": {"o": owner, "n": number}}) or "{}")
    project = ((data.get("data") or {}).get("repositoryOwner") or {}).get("projectV2") or {}
    nodes = lambda key: [n for n in (project.get(key) or {}).get("nodes", []) if n]  # noqa: E731
    return Board(
        {n["name"]: View(n["id"], n["name"]) for n in nodes("views")},
        {n["name"]: n["databaseId"] for n in nodes("fields") if n.get("databaseId")},
        tuple(Workflow(n["id"], n["name"], n["enabled"]) for n in nodes("workflows")),
        {n["name"]: n["id"] for n in nodes("fields") if n.get("id")},
    )


def view_body(view: board_spec.View, ids: dict[str, int]) -> dict:
    """Return the REST body that creates one view of the definition, with the fields the board has."""
    body: dict = {"name": view.name, "layout": view.layout.split("_")[0].lower(), "filter": view.filter}
    body["visible_fields"] = [ids[n] for n in view.visible if n in ids and n not in REST_HIDDEN]
    body["sort_by"] = [[ids[s.field], s.direction.lower()] for s in view.sort if s.field in ids]
    if view.column_by:
        body["vertical_group_by"] = [ids[n] for n in view.column_by if n in ids]
    if view.group_by:
        body["group_by"] = [ids[n] for n in view.group_by if n in ids]
    return body


def create_missing(path: str, number: int, board: Board, gh: Gh = run_gh) -> list[str]:
    """Post the views of the definition the board lacks, then show the fields REST cannot; return what was done."""
    wanted = [v for v in board_spec.VIEWS if v.name not in board.views]
    if wanted and "Status" not in board.field_ids:
        raise RuntimeError("no field ids from the board")
    done = []
    for view in wanted:
        made = json.loads(gh("api", "-X", "POST", f"{path}/projectsV2/{number}/views", "--input", "-", body=view_body(view, board.field_ids)) or "{}")
        done.append(f"view created: {view.name}")
        if set(view.visible) & set(REST_HIDDEN):
            done.append(show_all(made.get("node_id", ""), view, board, gh))
    return done


def show_all(view_id: str, view: board_spec.View, board: Board, gh: Gh = run_gh) -> str:
    """Make the view show every field of the definition with GraphQL; where it cannot, say which to add by hand."""
    ids = [board.node_ids[n] for n in view.visible if n in board.node_ids]
    try:
        gh("api", "graphql", "--input", "-", body={"query": SHOW, "variables": {"v": view_id, "f": ids}})
    except RuntimeError:
        return f"note: in {view.name}, show {', '.join(REST_HIDDEN)} by hand (+ at the end of the header)"
    return f"view fields set: {view.name}"


def match_workflows(board: Board, gh: Gh = run_gh) -> list[str]:
    """New board only: delete the workflows that are on but off in the definition; say what must be turned on by hand."""
    done = []
    for flow in (w for w in board.workflows if w.enabled and w.name not in board_spec.WORKFLOWS_ON):
        try:
            gh("api", "graphql", "--input", "-", body={"query": DELETE_WORKFLOW, "variables": {"w": flow.id}})
            done.append(f"workflow removed: {flow.name}")
        except RuntimeError:
            done.append(f"note: turn off the workflow '{flow.name}' by hand (board menu, Workflows)")
    on = {w.name for w in board.workflows if w.enabled}
    done += [f"note: turn on the workflow '{n}' by hand (board menu, Workflows)" for n in board_spec.WORKFLOWS_ON if n not in on]
    return done


def manual_steps(owner_web: str, number: int) -> str:
    """Return the four steps that add the views by hand, for a host without the views API, from the definition."""
    backlog, board = board_spec.VIEWS
    shown = lambda view: ", ".join(view.visible)  # noqa: E731
    return "\n".join(
        [
            "note: this GitHub has no API for views, add them by hand (2 minutes):",
            f"  1. Open the board: {owner_web}/projects/{number}",
            f"  2. Rename {DEFAULT_VIEW} to Backlog; filter {backlog.filter}; sort by Priority, then Package; fields: {shown(backlog)}",
            f"  3. Add a view Board, layout Board; filter {board.filter}; sort by Priority; fields: {shown(board)}",
            "  4. In Board, set Column by: Status",
        ]
    )


def build(owner: str = OWNER, number: int = PROJECT, gh: Gh = run_gh, web: str = WEB, new: bool = False) -> list[str]:
    """Create the views that are missing and delete View 1 (and, on a new board, match the workflows).

    Returns what was done, or the manual steps when this GitHub has no views API.
    """
    path = f"users/{owner}"
    try:
        path = owner_path(owner, gh)
        board = read_board(owner, number, gh)
        done = create_missing(path, number, board, gh)
    except (RuntimeError, ValueError, KeyError, TypeError) as error:
        return [f"views not built ({str(error)[:80]})", manual_steps(f"{web}/{path}", number)]
    if DEFAULT_VIEW in board.views:
        done.append(delete_default(board.views[DEFAULT_VIEW], gh))
    return done + (match_workflows(board, gh) if new else [])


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
