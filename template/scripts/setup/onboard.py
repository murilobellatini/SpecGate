#!/usr/bin/env python3
"""Onboard this repo to the SDD workflow on GitHub: board, columns, fields, labels, hooks. Safe to run again.

Usage: python scripts/setup/onboard.py            first asks where code and data may go (company or open), then creates what is missing
       python scripts/setup/onboard.py --data company|open --yes   the owner's answer, for a run with no terminal (an AI agent)
       python scripts/setup/onboard.py --brand   only the look: asks about the app icon and palette (a terminal), then saves them
         flags: --icon PATH  --brand-from HEX  --brand-to HEX  --app-name TEXT  --tagline TEXT  (no flag and no terminal: nothing changes)
       python scripts/setup/onboard.py --fields   only add the board fields that are missing (runs after a kit update)
       python scripts/setup/onboard.py --adopt    only set old docs, releases and commits aside (runs after a kit update)
       python scripts/setup/onboard.py --ruleset  also apply the main ruleset (ask the owner in chat first)
       python scripts/setup/onboard.py --disable-ruleset   turn the ruleset off at once
Board: always built by code, never copied: columns, fields, and the views Backlog and Board (scripts/setup/board_views.py).
Look: colours come from --brand-from/--brand-to, else are picked from the icon (.svg or .png), else the kit pair; saved as SDD_BRAND_* in .sdd/config.env.
Needs: gh signed in with the `project` scope (gh auth refresh -s project). Settings come from .sdd/config.env.
After it: add the repo secret BOARD_TOKEN (a token with repo and project scopes) so CI can read and move the board.
"""

from __future__ import annotations

import os
import re
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generators"))
from ghfriendly import explain  # noqa: E402
import brand  # noqa: E402
from brand import clean_hex, resolve  # noqa: E402
from sddconfig import LANGUAGE, OWNER, PROJECT_TITLE, REPO, REPO_NAME, ROOT, TEMPLATE_BOARD  # noqa: E402
import board_spec  # noqa: E402
import board_views  # noqa: E402
import data_check  # noqa: E402

COLUMNS = [o.name for o in board_spec.STATUS]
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


def template_note(argv: list[str], configured: str = TEMPLATE_BOARD) -> str:
    """Return one note when an old template board setting is given: it is ignored, the board is built by code."""
    if "--template-board" in argv or configured.strip():
        return "note: --template-board and SDD_TEMPLATE_BOARD are gone, the board is built by code (remove the setting)"
    return ""


def ensure_project() -> dict:
    """Create the board from scratch when missing, link it to the repo, and return it ("new": True when made now)."""
    project = find_project()
    if project:
        print(f"board exists: #{project['number']} {PROJECT_TITLE}")
        return project
    gh("project", "create", "--owner", OWNER, "--title", PROJECT_TITLE, "--format", "json")
    project = find_project() or sys.exit("board was created but not found")
    gh("project", "link", str(project["number"]), "--owner", OWNER, "--repo", REPO, check=False)
    print(f"board created: #{project['number']} {PROJECT_TITLE}")
    return {**project, "new": True}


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


CREATE_FIELD = """mutation($p:ID!,$n:String!,$t:ProjectV2CustomFieldType!,$o:[ProjectV2SingleSelectFieldOptionInput!]){
  createProjectV2Field(input:{projectId:$p,name:$n,dataType:$t,singleSelectOptions:$o}){projectV2Field{... on ProjectV2FieldCommon{id}}}}"""
SET_OPTIONS = """mutation($f:ID!,$o:[ProjectV2SingleSelectFieldOptionInput!]){
  updateProjectV2Field(input:{fieldId:$f,singleSelectOptions:$o}){projectV2Field{... on ProjectV2FieldCommon{id}}}}"""


def graphql(query: str, variables: dict) -> subprocess.CompletedProcess[str]:
    """Run one GraphQL call through gh with typed variables; the caller reads returncode."""
    body = json.dumps({"query": query, "variables": variables})
    return subprocess.run(["gh", "api", "graphql", "--input", "-"], input=body, capture_output=True, text=True)


def options_input(options: tuple[board_spec.Option, ...]) -> list[dict[str, str]] | None:
    """Return the options as GraphQL input (name, colour, description), or None for a field without options."""
    return [{"name": o.name, "color": o.color, "description": o.description} for o in options] or None


def field_list(project: dict) -> list[dict]:
    """Return the board's fields as gh lists them."""
    return json.loads(gh("project", "field-list", str(project["number"]), "--owner", OWNER, "--format", "json", "--limit", "60"))["fields"]


def set_columns(project: dict) -> None:
    """Give the built-in Status field the six columns with their colours and descriptions; a board that has them stays."""
    status = next(f for f in field_list(project) if f["name"] == "Status")
    if [o["name"] for o in status.get("options", [])] == COLUMNS:
        print("columns ok")
        return
    done = graphql(SET_OPTIONS, {"f": status["id"], "o": options_input(board_spec.STATUS)})
    if done.returncode != 0:  # an older GitHub Enterprise Server may not take new options by API
        print(f"note: columns not set by API ({explain(done.stderr)[:80]}): edit the Status field by hand to " + ", ".join(COLUMNS))
        return
    print("columns set: " + ", ".join(COLUMNS))


def project_node_id(project: dict) -> str:
    """Return the board's node id (from the list, else from gh project view)."""
    return project.get("id") or json.loads(gh("project", "view", str(project["number"]), "--owner", OWNER, "--format", "json"))["id"]


def ensure_fields(project: dict) -> None:
    """Create the fields of the kit's board that are missing, in the defined order, options with colours.

    A field that exists stays as it is (an older board may have Package as text: the board scripts handle both).
    """
    have = {f["name"] for f in field_list(project)}
    missing = [f for f in board_spec.FIELDS if f.name not in have]
    node = project_node_id(project) if missing else ""
    for spec in missing:
        done = graphql(CREATE_FIELD, {"p": node, "n": spec.name, "t": spec.data_type, "o": options_input(spec.options)})
        if done.returncode != 0:
            sys.exit(f"field {spec.name} not created: {explain(done.stderr)}")
        print(f"field created: {spec.name}")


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


BRAND_FLAGS = {"--icon": "SDD_BRAND_ICON", "--brand-from": "SDD_BRAND_FROM", "--brand-to": "SDD_BRAND_TO", "--app-name": "SDD_APP_NAME", "--tagline": "SDD_TAGLINE"}
BRAND_DOC = (
    "# Your look. Palette: SDD_BRAND_FROM/TO (hex); empty means picked from SDD_BRAND_ICON (an .svg or .png path in the repo), else the kit pair.\n"
    "# SDD_APP_NAME and SDD_TAGLINE feed the README hero (scripts/generators/make_brand_hero.py); SDD_BRAND_CHIPS is optional, \"one|two|three\".\n"
    "# Change them, then run scripts/dev.sh banners.\n"
)


def brand_flags(argv: list[str]) -> dict[str, str]:
    """Return the config key and value of every brand flag in argv (--icon PATH and so on)."""
    found = {}
    for flag, key in BRAND_FLAGS.items():
        if flag in argv:
            index = argv.index(flag) + 1
            found[key] = argv[index] if index < len(argv) else ""
    return found


def ask_brand(ask=input) -> dict[str, str]:
    """Ask the owner about the icon and palette; return the answers (an empty dict when the app has neither)."""
    if ask("Does the app have an icon and a colour palette? [y/N] ").strip().lower() not in ("y", "yes"):
        return {}
    questions = (
        ("SDD_BRAND_ICON", "Icon path in this repo (.svg or .png, Enter to skip): "),
        ("SDD_BRAND_FROM", "Palette colour one, hex (Enter: picked from the icon): "),
        ("SDD_BRAND_TO", "Palette colour two, hex (Enter: picked from the icon): "),
        ("SDD_APP_NAME", "App name for the README hero (Enter to skip): "),
        ("SDD_TAGLINE", "Tagline (Enter to skip): "),
    )
    answers = {key: ask(text).strip() for key, text in questions}
    return {k: v for k, v in answers.items() if v}


def save_config(root: Path, values: dict[str, str]) -> None:
    """Write KEY="value" lines into root/.sdd/config.env: replace a key that is there, append the rest with their docs."""
    config = root / ".sdd" / "config.env"
    text = config.read_text()
    new = [k for k in values if not re.search(rf"(?m)^{k}=", text)]
    for key, value in values.items():
        line = f'{key}="{value}"'
        text = re.sub(rf"(?m)^{key}=.*$", lambda _: line, text) if key not in new else text
    if new:
        text = text.rstrip("\n") + "\n" + ("" if "SDD_BRAND_ICON" in text else BRAND_DOC)
        text += "".join(f'{k}="{values[k]}"\n' for k in new)
    config.write_text(text)


def setup_brand(argv: list[str], root: Path = ROOT, interactive: bool | None = None, ask=input) -> dict[str, str]:
    """Save the app's look. Flags win; with none and a terminal, ask; otherwise change nothing. Returns what was saved."""
    answers = brand_flags(argv)
    cfg = brand.config_values(root)
    asked_before = bool(cfg.get("SDD_BRAND_ICON") or cfg.get("SDD_APP_NAME"))
    if not answers and not asked_before and (sys.stdin.isatty() and sys.stdout.isatty() if interactive is None else interactive):
        answers = ask_brand(ask)
    for key in ("SDD_BRAND_FROM", "SDD_BRAND_TO"):
        if key in answers and not clean_hex(answers[key]):
            sys.exit(f"{key} must be a hex colour like #22d3ee, got: {answers[key]}")
        if key in answers:
            answers[key] = clean_hex(answers[key])
    if not answers:
        return {}
    found = resolve(root, answers.get("SDD_BRAND_FROM", ""), answers.get("SDD_BRAND_TO", ""), answers.get("SDD_BRAND_ICON", ""))
    if found.source == "icon":
        answers.setdefault("SDD_BRAND_FROM", found.start)
        answers.setdefault("SDD_BRAND_TO", found.end)
    save_config(root, answers)
    print(f"look saved in .sdd/config.env (colours {found.start} to {found.end}, from the {found.source}): run scripts/dev.sh banners")
    if found.note:
        print("note:", found.note)
    return answers


def main(argv: list[str]) -> int:
    """Run the onboarding steps."""
    if not OWNER or not REPO_NAME:
        sys.exit("fill SDD_OWNER and SDD_REPO in .sdd/config.env first")
    if "--brand" in argv:  # only the look
        setup_brand(argv, interactive=True if not brand_flags(argv) else None)
        return 0
    if "--disable-ruleset" in argv:
        ruleset(True)
        return 0
    if "--fields" in argv:  # after a kit update: add the board fields a newer kit needs
        ensure_fields(ensure_project())
        return 0
    if "--adopt" in argv:  # after a kit update: only set aside what an older repo cannot satisfy
        adopt_old_work()
        return 0
    choice = data_check.confirm(argv)  # before anything is created or sent
    data_check.save(choice)
    if choice.host != data_check.PUBLIC_HOST:
        os.environ["GH_HOST"] = choice.host
    setup_brand(argv)
    if note := template_note(argv):
        print(note)
    project = ensure_project()
    save_project_number(int(project["number"]))
    set_columns(project)
    ensure_fields(project)
    for line in board_views.build(OWNER, int(project["number"]), board_views.run_gh, new=bool(project.get("new"))):
        print(line)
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
