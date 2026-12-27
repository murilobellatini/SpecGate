#!/usr/bin/env python3
"""Fake `gh` for the demo: one made-up issue and board card in a JSON file ($DEMO_STATE), no network."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    """Answer the few gh calls the gate and the approval make; refuse every other one."""
    path = Path(os.environ["DEMO_STATE"])
    state = json.loads(path.read_text())
    out: object = None
    if argv[:2] == ["project", "item-list"]:
        out = {"items": [{"id": "ITEM", "content": {"number": 1}, "status": state["status"]}]}
    elif argv[:2] == ["project", "field-list"]:
        columns = ["Spec Review", "In Development", "Acceptance", "Done"]
        out = {"fields": [{"name": "Status", "id": "STATUS", "options": [{"id": c, "name": c} for c in columns]}]}
    elif argv[:2] == ["project", "view"]:
        out = {"id": "PROJECT"}
    elif argv[:2] == ["project", "item-edit"]:
        state["status"] = argv[argv.index("--single-select-option-id") + 1]
    elif argv[:2] == ["issue", "view"]:
        out = {"body": "Add a dark mode.\n\nEstimate: build 40k tokens, 10 min (demo)"}
    elif argv[:2] == ["issue", "comment"]:
        state["comments"].append(argv[argv.index("--body") + 1])
    elif argv[:1] == ["api"] and "/issues/1/comments" in argv[1]:
        out = [{"body": body} for body in state["comments"]]
    else:
        print(f"demo gh: not faked: {' '.join(argv)}", file=sys.stderr)
        return 1
    path.write_text(json.dumps(state))
    if out is not None:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
