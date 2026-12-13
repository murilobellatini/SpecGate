#!/usr/bin/env python3
"""The kit's board, defined in code: fields, options with colours, views and workflows. Onboarding builds exactly this.

Usage: python scripts/setup/board_spec.py --read OWNER NUMBER    print a board, normalised (fields, views, workflows) as JSON
       python scripts/setup/board_spec.py --diff OWNER NUMBER    list every difference between a board and this definition
Read only: neither command changes a board. The definition matches the kit's template board, plus the Files field.
The API cannot set: the order of fields inside a view, view numbers, or turn a workflow on or off.
"""

from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from typing import Literal

DataType = Literal["TEXT", "NUMBER", "SINGLE_SELECT"]
Layout = Literal["TABLE_LAYOUT", "BOARD_LAYOUT"]


@dataclass(frozen=True)
class Option:
    """One option of a single-select field."""

    name: str
    color: str = "GRAY"
    description: str = ""


@dataclass(frozen=True)
class Field:
    """A custom field of the board."""

    name: str
    data_type: DataType
    options: tuple[Option, ...] = ()


@dataclass(frozen=True)
class Sort:
    """One sort rule of a view."""

    field: str
    direction: Literal["ASC", "DESC"] = "ASC"


@dataclass(frozen=True)
class View:
    """A view of the board."""

    name: str
    layout: Layout
    filter: str
    visible: tuple[str, ...]
    sort: tuple[Sort, ...] = ()
    column_by: tuple[str, ...] = ()
    group_by: tuple[str, ...] = field(default=())


STATUS = (
    Option("Backlog", "BLUE", "Owner: drop ideas and requirements."),
    Option("Specification", "ORANGE", "Agent: drafts spec and PRD. Gate 0 (owner): requirements are correct, start."),
    Option("Spec Review", "BLUE", "Owner: reviews spec and PRD. The agent moves the card here when the draft is ready."),
    Option("In Development", "ORANGE", "Agent: builds, tests, merges on green. Gate 1 (owner): spec approved."),
    Option("Acceptance", "BLUE", "Owner: accepts, or sends back to In Development. The agent moves the card here after the merge."),
    Option("Done", "GRAY", "Gate 2 (owner): accepted and closed."),
)
MODELS = (Option("Haiku"), Option("Sonnet"), Option("Opus"))
FIELDS = (  # in this order: a view lists its fields in field order, the API cannot change it
    Field("Package", "SINGLE_SELECT", (Option("Delivery", "GREEN"), Option("Open source", "PURPLE"), Option("Future ideas", "ORANGE"), Option("Quality", "RED"))),
    Field("PRD", "TEXT"),
    Field("Waiting on", "TEXT"),
    Field("Priority", "SINGLE_SELECT", (Option("1 Critical", "RED"), Option("2 High", "ORANGE"), Option("3 Medium", "YELLOW"), Option("4 Low", "BLUE"))),
    Field("Queue", "NUMBER"),
    Field("Spec model", "SINGLE_SELECT", MODELS),
    Field("Build model", "SINGLE_SELECT", MODELS),
    Field("Skipped", "SINGLE_SELECT", (Option("Spec"), Option("Approval"), Option("Spec + approval"), Option("Other"))),
    Field("Estimate (k tokens)", "NUMBER"),
    Field("Actual (k tokens)", "NUMBER"),
    Field("Ratio", "NUMBER"),
    Field("Files", "TEXT"),
)
KIT_ONLY = ("Files",)  # needed by the kit (dev.sh agents), newer than the template board
VIEWS = (
    View("Backlog", "TABLE_LAYOUT", "status:Backlog", ("Title", "Status", "Created", "Updated", "Package", "Waiting on", "Priority", "Skipped"), (Sort("Priority"), Sort("Package"))),
    View(
        "Board",
        "BOARD_LAYOUT",
        "-status:Backlog",
        ("Title", "Assignees", "Status", "Linked pull requests", "Sub-issues progress", "Package", "Waiting on", "Priority", "Skipped"),
        (Sort("Priority"),),
        ("Status",),
    ),
)
WORKFLOWS_ON = ("Auto-add sub-issues to project",)
READ = """query($o:String!,$n:Int!){repositoryOwner(login:$o){... on ProjectV2Owner{projectV2(number:$n){
 fields(first:50){nodes{... on ProjectV2FieldCommon{name dataType} ... on ProjectV2SingleSelectField{options{name color description}}}}
 views(first:20){nodes{name layout filter visibleFields(first:40){nodes{... on ProjectV2FieldCommon{name}}}
   groupByFields(first:5){nodes{... on ProjectV2FieldCommon{name}}} verticalGroupByFields(first:5){nodes{... on ProjectV2FieldCommon{name}}}
   sortByFields(first:5){nodes{direction field{... on ProjectV2FieldCommon{name}}}}}}
 workflows(first:30){nodes{name enabled}}}}}}"""


def names(block: dict) -> list[str]:
    """Return the names in a GraphQL connection of fields."""
    return [n["name"] for n in (block or {}).get("nodes", []) if n]


def normalise(project: dict) -> dict:
    """Turn a GraphQL project into plain, comparable data: custom fields, views and the workflows that are on."""
    custom = ("TEXT", "NUMBER", "SINGLE_SELECT")
    fields = {
        f["name"]: {"type": f["dataType"], "options": [[o["name"], o["color"], o["description"]] for o in f.get("options", [])]}
        for f in project["fields"]["nodes"]
        if f and f.get("dataType") in custom
    }
    views = {
        v["name"]: {
            "layout": v["layout"],
            "filter": v["filter"] or "",
            "visible": names(v["visibleFields"]),
            "sort": [[s["field"]["name"], s["direction"]] for s in v["sortByFields"]["nodes"]],
            "column_by": names(v["verticalGroupByFields"]),
            "group_by": names(v["groupByFields"]),
        }
        for v in project["views"]["nodes"]
    }
    workflows = sorted(w["name"] for w in project["workflows"]["nodes"] if w["enabled"])
    return {"fields": fields, "views": views, "workflows_on": workflows}


def definition() -> dict:
    """Return this definition in the same normalised shape as a board read by normalise()."""
    fields = {"Status": {"type": "SINGLE_SELECT", "options": [list(asdict(o).values()) for o in STATUS]}}
    fields.update({f.name: {"type": f.data_type, "options": [list(asdict(o).values()) for o in f.options]} for f in FIELDS})
    views = {
        v.name: {
            "layout": v.layout,
            "filter": v.filter,
            "visible": list(v.visible),
            "sort": [[s.field, s.direction] for s in v.sort],
            "column_by": list(v.column_by),
            "group_by": list(v.group_by),
        }
        for v in VIEWS
    }
    return {"fields": fields, "views": views, "workflows_on": sorted(WORKFLOWS_ON)}


def comparable(kind: str, item: dict | None) -> dict | None:
    """Return a field or view ready to compare: a view's visible fields as a set, since the API cannot order them."""
    return {**item, "visible": sorted(item["visible"])} if kind == "views" and item else item


def diff(board: dict, wanted: dict, ignore: tuple[str, ...] = ()) -> list[str]:
    """Return one line per difference between a normalised board and the wanted shape."""
    found = [
        f"{kind[:-1]} {name}: board {json.dumps(board[kind].get(name))} / wanted {json.dumps(wanted[kind].get(name))}"
        for kind in ("fields", "views")
        for name in sorted(set(board[kind]) | set(wanted[kind]))
        if name not in ignore and comparable(kind, board[kind].get(name)) != comparable(kind, wanted[kind].get(name))
    ]
    if board["workflows_on"] != wanted["workflows_on"]:
        found.append(f"workflows on: board {board['workflows_on']} / wanted {wanted['workflows_on']}")
    return found


def read(owner: str, number: int) -> dict:
    """Read a board with gh (read only) and return it normalised."""
    body = json.dumps({"query": READ, "variables": {"o": owner, "n": number}})
    done = subprocess.run(["gh", "api", "graphql", "--input", "-"], input=body, capture_output=True, text=True, check=True)
    return normalise(json.loads(done.stdout)["data"]["repositoryOwner"]["projectV2"])


def main(argv: list[str]) -> int:
    """Print a board normalised, or its differences from this definition."""
    if len(argv) != 3 or argv[0] not in ("--read", "--diff"):
        print((__doc__ or "").strip())
        return 2
    board = read(argv[1], int(argv[2]))
    if argv[0] == "--read":
        print(json.dumps(board, indent=1))
        return 0
    found = diff(board, definition())
    print("\n".join(found) or "board matches the definition")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
