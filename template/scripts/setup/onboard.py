#!/usr/bin/env python3
"""Onboard this repo to the SDD workflow on GitHub: board, columns, fields, labels, hooks. Safe to run again.

Usage: python scripts/setup/onboard.py            create what is missing
       python scripts/setup/onboard.py --template-board OWNER/NUMBER   copy this board instead of the public one ("none": build from scratch)
       python scripts/setup/onboard.py --fields   only add the board fields that are missing (runs after a kit update)
       python scripts/setup/onboard.py --adopt    only set old docs, releases and commits aside (runs after a kit update)
       python scripts/setup/onboard.py --ruleset  also apply the main ruleset (ask the owner in chat first)
       python scripts/setup/onboard.py --disable-ruleset   turn the ruleset off at once
Template board: --template-board, else SDD_TEMPLATE_BOARD in .sdd/config.env, else the public kit board. A private one works when gh can read it.
Needs: gh signed in with the `project` scope (gh auth refresh -s project). Settings come from .sdd/config.env.
After it: add the repo secret BOARD_TOKEN (a token with repo and project scopes) so CI can read and move the board.
"""

from __future__ import annotations

import re
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from ghfriendly import explain  # noqa: E402
from sddconfig import LANGUAGE, OWNER, PROJECT_TITLE, REPO, REPO_NAME, ROOT, TEMPLATE_BOARD  # noqa: E402

COLUMNS = ["Backlog", "Specification", "Spec Review", "In Development", "Acceptance", "Done"]
TEXT_FIELDS = ["Waiting on", "PRD", "Package", "Files"]
NUMBER_FIELDS = ["Estimate (k tokens)", "Actual (k tokens)", "Ratio"]
SELECT_FIELDS = {
    "Priority": ["1 Critical", "2 High", "3 Medium", "4 Low"],
    "Spec model": ["Haiku", "Sonnet", "Opus"],
    "Build model": ["Haiku", "Sonnet", "Opus"],
    "Skipped": ["Spec", "Approval", "Spec + approval", "Other"],
}
LABELS = {
    "needs-rewrite": ("fbca04", "Text breaks the writing style: shorten it (skill write-short)"),"kit-update": ("d93f0b", "A kit update clashed with local edits: resolve it first"), "skipped-step": ("b60205", "A step (spec, approval) was skipped on purpose: the owner can step in"), "needs-fix": ("d73a4a", "Red or conflicting PR: an agent fixes it, then re-queues")}


def gh(*args: str, check: bool = True) -> str:
    """Run gh and return its stdout; a failure stops with its message."""
    done = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and done.returncode != 0:
        sys.exit(f"gh {' '.join(args[:3])} failed: {explain(done.stderr)}")
    return done.stdout


def find_project() -> dict | None:
    """Return the owner's project with the configured title, or None."""
    rows = json.loads(gh("project", "list", "--owner", OWNER, "--format", "json", "--limit", "100"))["projects"]
    return next((p for p in rows if p["title"] == PROJECT_TITLE), None)


PUBLIC_TEMPLATE_BOARD = "murilobellatini/2"  # the kit's public board with the Backlog table and Kanban board views


def parse_board(text: str) -> tuple[str, str] | None:
    """Turn "owner/number" into (owner, number); "none" or an empty text means no template, anything else stops."""
    text = text.strip()
    if text.lower() in ("", "none"):
        return None
    owner, _, number = text.partition("/")
    if not owner or not number.isdigit():
        sys.exit(f"template board must read OWNER/NUMBER or none, got: {text}")
    return owner, number


def pick_template(argv: list[str]) -> tuple[str, str] | None:
    """The board to copy: the --template-board flag, else SDD_TEMPLATE_BOARD, else the public kit board."""
    if "--template-board" in argv:
        index = argv.index("--template-board") + 1
        return parse_board(argv[index] if index < len(argv) else "")
    return parse_board(TEMPLATE_BOARD or PUBLIC_TEMPLATE_BOARD)


def copy_template_board(template: tuple[str, str]) -> bool:
    """Copy the template board (both views, all fields) to the owner; return False when it cannot be read."""
    done = subprocess.run(
        ["gh", "project", "copy", template[1], "--source-owner", template[0], "--target-owner", OWNER, "--title", PROJECT_TITLE, "--format", "json"],
        capture_output=True,
        text=True,
    )
    return done.returncode == 0


def ensure_project(template: tuple[str, str] | None = None) -> dict:
    """Create the board when missing (copy of the template board, else from scratch), link it, and return it."""
    project = find_project()
    if project:
        print(f"board exists: #{project['number']} {PROJECT_TITLE}")
        return project
    if template and copy_template_board(template):
        print("board copied from the template: Backlog table and Kanban board views")
    else:
        gh("project", "create", "--owner", OWNER, "--title", PROJECT_TITLE, "--format", "json")
        print(
            "note: no readable template board, created from scratch: add two views by hand, Backlog (table) and Board (Kanban)"
        )
    project = find_project() or sys.exit("board was created but not found")
    gh("project", "link", str(project["number"]), "--owner", OWNER, "--repo", REPO, check=False)
    print(f"board created: #{project['number']} {PROJECT_TITLE}")
    return project


def save_project_number(number: int) -> None:
    """Write the real board number into .sdd/config.env, so every script reads the board that was just made."""
    config = ROOT / ".sdd" / "config.env"
    text = config.read_text()
    if re.search(r"(?m)^SDD_PROJECT_NUMBER=", text):
        text = re.sub(r"(?m)^SDD_PROJECT_NUMBER=.*$", f"SDD_PROJECT_NUMBER={number}", text)
    else:
        text = text.rstrip("\n") + f"\nSDD_PROJECT_NUMBER={number}\n"
    if text != config.read_text():
        config.write_text(text)
        print(f"SDD_PROJECT_NUMBER set to {number} in .sdd/config.env: commit it")


def set_columns(project: dict) -> None:
    """Replace the options of the built-in Status field with the six columns."""
    fields = json.loads(gh("project", "field-list", str(project["number"]), "--owner", OWNER, "--format", "json"))[
        "fields"
    ]
    status = next(f for f in fields if f["name"] == "Status")
    if [o["name"] for o in status.get("options", [])] == COLUMNS:
        print("columns ok")
        return
    options = ",".join(["{name:" + json.dumps(c) + ',color:GRAY,description:""}' for c in COLUMNS])
    field_id = json.dumps(status["id"])
    query = (
        "mutation{updateProjectV2Field(input:{fieldId:" + field_id + ",singleSelectOptions:[" + options + "]})"
        "{projectV2Field{... on ProjectV2SingleSelectField{id}}}}"
    )
    gh("api", "graphql", "-f", f"query={query}")
    print("columns set: " + ", ".join(COLUMNS))


def ensure_fields(project: dict) -> None:
    """Create the text and select fields that are missing."""
    number = str(project["number"])
    have = {
        f["name"]
        for f in json.loads(gh("project", "field-list", number, "--owner", OWNER, "--format", "json"))["fields"]
    }
    for name in TEXT_FIELDS:
        if name not in have:
            gh("project", "field-create", number, "--owner", OWNER, "--name", name, "--data-type", "TEXT")
            print(f"field created: {name}")
    for name in NUMBER_FIELDS:
        if name not in have:
            gh("project", "field-create", number, "--owner", OWNER, "--name", name, "--data-type", "NUMBER")
            print(f"field created: {name}")
    for name, options in SELECT_FIELDS.items():
        if name not in have:
            gh(
                "project",
                "field-create",
                number,
                "--owner",
                OWNER,
                "--name",
                name,
                "--data-type",
                "SINGLE_SELECT",
                "--single-select-options",
                ",".join(options),
            )
            print(f"field created: {name}")


def adopt_old_work() -> None:
    """An existing repo: old docs findings, old releases and old commits are set aside once, so only new work is judged.

    Safe to run again, also after a kit update: the docs baseline is written only when missing, and config keys the
    newer kit added are appended.
    """
    if not (ROOT / ".sdd" / "docs-baseline.txt").exists():
        subprocess.run([sys.executable, str(ROOT / "scripts/checks/check_docs.py"), "--adopt"], cwd=ROOT, check=False)
    config = ROOT / ".sdd" / "config.env"
    text = config.read_text()
    version = (ROOT / "VERSION").read_text().strip() if (ROOT / "VERSION").exists() else "0.0.0"
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    for key, value in (("SDD_RELEASES_FROM", version), ("SDD_TRACK_FROM", head)):
        if not re.search(rf"(?m)^{key}=", text):
            text = text.rstrip("\n") + f"\n{key}=\n"
    if re.search(r"(?m)^SDD_RELEASES_FROM=(0\.0\.0)?$", text):
        text = re.sub(r"(?m)^SDD_RELEASES_FROM=(0\.0\.0)?$", f"SDD_RELEASES_FROM={version}", text)
    if head and re.search(r"(?m)^SDD_TRACK_FROM=$", text):
        text = text.replace("SDD_TRACK_FROM=", f"SDD_TRACK_FROM={head}", 1)
    config.write_text(text)


def language_issue() -> None:
    """Python gets the typed-data check (check_shapes.py). Any other language gets an issue to write one, created by code."""
    if LANGUAGE == "python":
        for check in (["check_shapes.py"], ["check_code.py", "docstrings"], ["check_code.py", "nesting"]):  # adopt old code: write the baselines
            subprocess.run([sys.executable, str(ROOT / "scripts/checks" / check[0]), *check[1:]], cwd=ROOT, check=False)
        return
    body = (
        f"The constitution asks for data classes, literal types and constants that never change. Python has `check_shapes.py`; {LANGUAGE} "
        "has no such check yet. Add one in `scripts/checks/`, run it from `scripts/dev.sh check lint`, and keep a list of old uses that only shrinks.\n\n"
        "**Check before closing**\n- [ ] A new loose shape makes `scripts/dev.sh check` fail: [check script](scripts/checks) (owner)\n\n"
        "Related: none, created at onboarding.\n\nPRD: No PRD: a small check, the constitution is the spec"
    )
    done = subprocess.run([sys.executable, str(ROOT / "scripts/board/new_issue.py"), f"Typed data check for {LANGUAGE}", "--body", body, "--priority", "3"], cwd=ROOT, capture_output=True, text=True)
    print("typed-data issue: " + (done.stdout.strip() or done.stderr.strip())[-200:])


def ensure_labels() -> None:
    """Create the repo labels the merge queue uses."""
    for name, (color, text) in LABELS.items():
        gh("label", "create", name, "--repo", REPO, "--color", color, "--description", text, "--force")
    print("labels ok")


def ruleset(disable: bool) -> None:
    """Apply (or turn off) the main ruleset."""
    body = json.loads((ROOT / ".github" / "main-ruleset.json").read_text())
    if disable:
        body["enforcement"] = "disabled"
    existing = json.loads(gh("api", f"repos/{REPO}/rulesets"))
    current = next((r for r in existing if r["name"] == body["name"]), None)
    args = [
        "api",
        f"repos/{REPO}/rulesets" + (f"/{current['id']}" if current else ""),
        "-X",
        "PUT" if current else "POST",
        "--input",
        "-",
    ]
    done = subprocess.run(["gh", *args], input=json.dumps(body), capture_output=True, text=True)
    if done.returncode != 0:
        sys.exit(f"ruleset failed: {done.stderr.strip()}")
    print("ruleset " + ("disabled" if disable else "applied"))


def main(argv: list[str]) -> int:
    """Run the onboarding steps."""
    if not OWNER or not REPO_NAME:
        sys.exit("fill SDD_OWNER and SDD_REPO in .sdd/config.env first")
    if "--disable-ruleset" in argv:
        ruleset(True)
        return 0
    if "--fields" in argv:  # after a kit update: add the board fields a newer kit needs
        ensure_fields(ensure_project(pick_template(argv)))
        return 0
    if "--adopt" in argv:  # after a kit update: only set aside what an older repo cannot satisfy
        adopt_old_work()
        return 0
    project = ensure_project(pick_template(argv))
    save_project_number(int(project["number"]))
    set_columns(project)
    ensure_fields(project)
    ensure_labels()
    adopt_old_work()
    language_issue()
    try:
        from show_field import show  # noqa: PLC0415

        shown = show("Skipped", OWNER, int(project["number"]))
        print("Skipped shown in: " + (", ".join(shown) if shown else "every view"))
        from show_field import arrange  # noqa: PLC0415

        arrange(OWNER, int(project["number"]))
    except RuntimeError as error:
        print(f"warning: could not show the Skipped field in the views ({error}); run scripts/setup/show_field.py")
    subprocess.run(["bash", "scripts/hooks/install-hooks.sh"], cwd=ROOT, check=False)
    subprocess.run([sys.executable, "scripts/setup/check_post_merge.py"], cwd=ROOT, check=False)  # one issue when a post-merge step fails
    if "--ruleset" in argv:
        ruleset(False)
    print(f"\nboard number: {project['number']} (saved in .sdd/config.env)")
    print("next: add the repo secret BOARD_TOKEN, then ask me for gate 0 on your first issue")
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
