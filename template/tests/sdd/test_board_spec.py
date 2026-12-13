"""The kit's board definition matches the template board, field by field and view by view (SPEC v0.35.1 of the kit)."""

import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts" / "setup"))
import board_spec  # noqa: E402

SNAPSHOT = Path(__file__).parent / "data" / "template-board.json"  # board_spec.py --read of the template board, 2026-12-13


def test_definition_matches_template_snapshot() -> None:
    """AC9: fields, types, options with colours and descriptions, views (filter, sort, columns, visible fields in order)
    and the workflows that are on equal the recorded template board; only the kit's own Files field is extra."""
    template = json.loads(SNAPSHOT.read_text())
    built = board_spec.definition()
    assert {k: v for k, v in built["fields"].items() if k not in board_spec.KIT_ONLY} == template["fields"]
    assert list(built["fields"])[: len(template["fields"])] == list(template["fields"])  # field order sets view column order
    assert built["views"] == template["views"]
    assert built["workflows_on"] == template["workflows_on"]


def test_diff_names_every_gap() -> None:
    """board_spec --diff names a missing view, a wrong option colour and an extra workflow."""
    template = json.loads(SNAPSHOT.read_text())
    board = json.loads(json.dumps(template))
    del board["views"]["Board"]
    board["fields"]["Priority"]["options"][0][1] = "GRAY"
    board["workflows_on"].append("Item closed")
    found = "\n".join(board_spec.diff(board, template))
    assert "view Board" in found and "field Priority" in found and "workflows on" in found
    assert board_spec.diff(template, template) == []
