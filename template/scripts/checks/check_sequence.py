#!/usr/bin/env python3
"""A change to code logic ships with an updated sequence diagram, so the flow is always drawn.

Usage: python scripts/checks/check_sequence.py [--range origin/main..HEAD] [--files "a b c"]
Rule: when a code file under the logic folders (`SDD_LOGIC_DIRS`, default `src`; not a test) changes, a changed spec or doc under `specs/` or `docs/` must hold a Mermaid
`sequenceDiagram`. Doc-only and test-only changes pass. Colour code (one legend for all diagrams): green new, yellow changed,
grey unchanged, red removed (see specs/TEMPLATE-SPEC.md). Skill `spec` asks for the diagram; exit 1 with the fix.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import LOGIC_DIRS  # noqa: E402

ROOT = Path.cwd() if (Path.cwd() / ".sdd").exists() else Path(__file__).resolve().parents[2]
CODE_DIRS = tuple(d.rstrip("/") + "/" for d in LOGIC_DIRS)
DOC_DIRS = ("specs/", "docs/")
CODE_SUFFIXES = (".py", ".ts", ".js", ".sh", ".go", ".rs")


def is_logic(path: str) -> bool:
    """Return True for a code file under a logic folder that is not a test."""
    name = Path(path).name
    return path.startswith(CODE_DIRS) and path.endswith(CODE_SUFFIXES) and not (name.startswith("test_") or name.endswith("_test.py") or "/tests/" in path or name == "__init__.py")


def has_diagram(path: str, root: Path = ROOT) -> bool:
    """Return True when the changed doc holds a Mermaid sequence diagram."""
    file = root / path
    return path.startswith(DOC_DIRS) and path.endswith(".md") and file.exists() and "sequenceDiagram" in file.read_text()


def problem(files: list[str], root: Path = ROOT) -> str:
    """Return the message when logic changed without a diagram, else an empty string."""
    logic = [f for f in files if is_logic(f)]
    if logic and not any(has_diagram(f, root) for f in files):
        return f"{len(logic)} logic file(s) changed (e.g. {logic[0]}) but no changed spec or doc holds a sequenceDiagram: draw the flow in the SPEC (colours: green new, yellow changed, grey unchanged, red removed)"
    return ""


def changed_files(rng: str) -> list[str]:
    """Return the file names changed in the git range."""
    done = subprocess.run(["git", "diff", "--name-only", rng], cwd=ROOT, capture_output=True, text=True)
    return done.stdout.split() if done.returncode == 0 else []


def main(argv: list[str]) -> int:
    """Check the range (or --files) and print the problem."""
    files = argv[argv.index("--files") + 1].split() if "--files" in argv else changed_files(argv[argv.index("--range") + 1] if "--range" in argv else "origin/main..HEAD")
    message = problem(files)
    print(f"sequence: {message or 'ok'}")
    return 1 if message else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
