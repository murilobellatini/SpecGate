#!/usr/bin/env python3
"""Board fields a card must have before it moves on, and a command to fill them.

Usage: python scripts/board/fields.py check <issue> "<Column>"     list the fields still empty for that column
       python scripts/board/fields.py set <issue> "<Field>" "<value>"   fill one field (text, number or option)
Rule: a field is required from the column where the work needs it, and stays optional before. Files lists the files and folders the work touches (`a/b.py, docs/`): `dev.sh agents` groups cards by it. Always optional:
Waiting on, Skipped (set only when a step is skipped). Set by code: Queue, and Estimate, Actual and Ratio when `board effort` records them
(from issue SDD_EFFORT_FROM on they are required in the columns that need them). Needs gh with the project scope.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Final

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from boardcache import field_list, forget, item_list, project_id  # noqa: E402
from sddconfig import EFFORT_FROM, OWNER, PROJECT  # noqa: E402

REQUIRED: Final[tuple[tuple[str, tuple[str, ...]], ...]] = (
    ("Specification", ("Package", "Priority")),
    ("Spec Review", ("Package", "Priority", "PRD", "Spec model")),
    ("In Development", ("Package", "Priority", "PRD", "Spec model", "Build model", "Files", "Estimate (k tokens)")),
    ("Acceptance", ("Package", "Priority", "PRD", "Spec model", "Build model", "Files", "Estimate (k tokens)", "Actual (k tokens)", "Ratio")),
    ("Done", ("Package", "Priority", "PRD", "Spec model", "Build model", "Files", "Estimate (k tokens)", "Actual (k tokens)", "Ratio")),
)


NUMBER_FIELDS: Final[tuple[str, ...]] = ("Queue", "Ratio", "Estimate (k tokens)", "Actual (k tokens)")
EFFORT_FIELDS: Final[tuple[str, ...]] = ("Estimate (k tokens)", "Actual (k tokens)", "Ratio")
LATE_FIELDS: Final[tuple[str, ...]] = (*EFFORT_FIELDS, "Files")  # added after the first kits: required from issue SDD_EFFORT_FROM on


def required_for(column: str, issue: int) -> tuple[str, ...]:
    """Return the fields the column needs. Effort fields and Files count from issue SDD_EFFORT_FROM on."""
    return tuple(n for n in dict(REQUIRED).get(column, ()) if n not in LATE_FIELDS or issue >= EFFORT_FROM)


def missing(column: str, issue: int, card: dict) -> list[str]:
    """Return the required fields that are empty on the card (item-list keys are the lowercase field names)."""
    have = {k.lower(): v for k, v in card.items()}  # gh writes "PRD" as "pRD": compare without case
    return [n for n in required_for(column, issue) if not have.get(n.lower())]


def gh(*args: str) -> str:
    """Run gh and return its output; a failure raises with gh's own message."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stderr.strip())
    return done.stdout


def card_of(issue: int) -> tuple[dict, str]:
    """Return the board item of the issue and its id."""
    for fresh in (False, True):  # a card added a moment ago is missing from a cached read: read again once
        if fresh:
            forget()
        items = item_list()
        item = next((i for i in items["items"] if (i.get("content") or {}).get("number") == issue), None)
        if item:
            break
    if item is None:
        raise RuntimeError(f"issue #{issue} is not on the board")
    return item, item["id"]


def check_move(issue: int, column: str) -> str:
    """Return a message naming the empty required fields and how to fill them, or an empty string."""
    card, _ = card_of(issue)
    gaps = missing(column, issue, card)
    if not gaps:
        return ""
    how = "; ".join(f'scripts/dev.sh board field {issue} "{g}" "<value>"' for g in gaps)
    return f"#{issue} cannot go to {column}: fill {', '.join(gaps)}. {how}"


def set_field(issue: int, name: str, value: str) -> str:
    """Write one field of the card."""
    _, item_id = card_of(issue)
    project = project_id()
    fields = field_list()["fields"]
    field = next((f for f in fields if f["name"] == name), None)
    if field is None:
        raise RuntimeError(f"no field named {name}")
    base = ["project", "item-edit", "--id", item_id, "--project-id", project, "--field-id", field["id"]]
    if field.get("options"):
        option = next((o["id"] for o in field["options"] if o["name"] == value), None)
        if option is None:
            raise RuntimeError(f"{name} options: {', '.join(o['name'] for o in field['options'])}")
        gh(*base, "--single-select-option-id", option)
    elif name in NUMBER_FIELDS and value.replace(".", "", 1).isdigit():
        gh(*base, "--number", value)
    else:
        gh(*base, "--text", value)
    forget()
    return f"#{issue} {name} = {value}"


def main(argv: list[str]) -> int:
    """Run check or set."""
    try:
        if argv[:1] == ["check"] and len(argv) == 3:
            message = check_move(int(argv[1]), argv[2])
            print(message or "fields ok")
            return 1 if message else 0
        if argv[:1] == ["set"] and len(argv) == 4:
            print(set_field(int(argv[1]), argv[2], argv[3]))
            return 0
    except RuntimeError as error:
        print(f"fields: {error}")
        return 1
    print((__doc__ or "").strip())
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
