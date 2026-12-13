#!/usr/bin/env python3
"""Show a board field in every view of the project, so it is prominent and transparent (default: Skipped).

Usage: python scripts/setup/show_field.py [FieldName] [--project N] [--owner LOGIN]
       python scripts/setup/show_field.py --arrange [--project N]     Backlog shows exactly these columns (GitHub keeps its own column order; drag once in the UI)
Uses GitHub's updateProjectV2View. Onboarding calls it for the Skipped field; run it again any time a view hides the field.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import OWNER, PROJECT  # noqa: E402

READ = """query($o:String!,$n:Int!){repositoryOwner(login:$o){... on ProjectV2Owner{projectV2(number:$n){
  fields(first:50){nodes{... on ProjectV2FieldCommon{id name} ... on ProjectV2SingleSelectField{id name}}}
  views(first:20){nodes{id name visibleFields(first:50){nodes{... on ProjectV2FieldCommon{name}}}}}}}}}"""
WRITE = "mutation($v:ID!,$f:[ID!]!){updateProjectV2View(input:{viewId:$v,configuration:{visibleFieldIds:$f}}){projectV2View{id}}}"


def gh_graphql(query: str, variables: dict) -> dict:
    """Run a GraphQL call through gh (JSON body keeps ID lists typed) and return its data."""
    done = subprocess.run(["gh", "api", "graphql", "--input", "-"], input=json.dumps({"query": query, "variables": variables}), capture_output=True, text=True)
    body = json.loads(done.stdout or "{}")
    if done.returncode != 0 or body.get("errors"):
        raise RuntimeError((body.get("errors") or [{"message": done.stderr.strip()}])[0]["message"])
    return body["data"]


def show(field: str, owner: str = OWNER, number: int = int(PROJECT)) -> list[str]:
    """Add the field to every view that hides it; return the names of the views changed.

    Field ids come from the project's field list by name: the ids a view reports for single-select fields have the wrong type.
    """
    project = gh_graphql(READ, {"o": owner, "n": number})["repositoryOwner"]["projectV2"]
    ids = {f["name"]: f["id"] for f in project["fields"]["nodes"] if f}
    if field not in ids:
        raise RuntimeError(f"the board has no field '{field}': run scripts/setup/onboard.py first")
    changed = []
    for view in project["views"]["nodes"]:
        names = [f["name"] for f in view["visibleFields"]["nodes"] if f]
        if field not in names:
            gh_graphql(WRITE, {"v": view["id"], "f": [ids[n] for n in names + [field]]})
            changed.append(view["name"])
    return changed


BACKLOG_COLUMNS = ("Title", "Status", "Package", "Priority", "Skipped", "Waiting on", "Created", "Updated")


def arrange(owner: str = OWNER, number: int = int(PROJECT)) -> bool:
    """Make the Backlog table show exactly BACKLOG_COLUMNS (those the board has); return True when it changed. The API cannot set the order."""
    project = gh_graphql(READ, {"o": owner, "n": number})["repositoryOwner"]["projectV2"]
    ids = {f["name"]: f["id"] for f in project["fields"]["nodes"] if f}
    view = next((v for v in project["views"]["nodes"] if v["name"] == "Backlog"), None)
    if view is None:
        return False
    current = [f["name"] for f in view["visibleFields"]["nodes"] if f]
    wanted = [n for n in BACKLOG_COLUMNS if n in ids]
    if sorted(current) == sorted(wanted):
        return False
    gh_graphql(WRITE, {"v": view["id"], "f": [ids[n] for n in wanted]})
    return True


def main(argv: list[str]) -> int:
    """Show the field (default Skipped) in all views of the configured board."""
    names = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or not argv[i - 1].startswith("--"))]
    if "--arrange" in argv:
        print("Backlog columns " + ("arranged" if arrange(OWNER, int(argv[argv.index("--project") + 1]) if "--project" in argv else int(PROJECT)) else "already in order"))
        return 0
    field = names[0] if names else "Skipped"
    owner = argv[argv.index("--owner") + 1] if "--owner" in argv else OWNER
    number = int(argv[argv.index("--project") + 1]) if "--project" in argv else int(PROJECT)
    changed = show(field, owner, number)
    print(f"{field}: " + (f"now shown in {', '.join(changed)}" if changed else "already shown in every view"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
