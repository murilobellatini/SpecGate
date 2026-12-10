#!/usr/bin/env python3
"""Readable, typed data in Python: data classes instead of loose dicts and tuples, tuples for fixed lists.

Usage: python scripts/checks/check_shapes.py [--shrink] [path ...]       default paths: SDD_CODE_DIRS without tests
Rules (constitution, Typed data): (1) no `dict[str, Any]` in an annotation: use a data class (or TypedDict);
(2) no `tuple[A, B]` return type: return a data class; (3) a module constant written in CAPITALS is a `tuple` or `frozenset`,
not a `list`. Fixed words (status, severity, action) are `Literal` types or enums; review enforces that part.
Old uses sit in `.sdd/shapes-baseline.txt`, one `path::function::rule` per line. A new use fails; a listed use that is gone also
fails until you remove it (`--shrink` does), so the list only gets shorter. First run writes the baseline (CI refuses to).
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline import compare, gate  # noqa: E402,F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import CODE_DIRS, CODE_SKIP  # noqa: E402

ROOT = Path.cwd() if (Path.cwd() / ".sdd").exists() else Path(__file__).resolve().parents[2]
DICT_ANY = "dict[str,Any]"


def annotation_text(node: ast.expr | None) -> str:
    """Return an annotation as source text without spaces, or an empty string."""
    return ast.unparse(node).replace(" ", "") if node is not None else ""


def is_fixed_tuple(text: str) -> bool:
    """Return True for `tuple[A, B]` (a fixed-shape return), False for `tuple[A, ...]` and other types."""
    return text.lower().startswith("tuple[") and not text.endswith(",...]")


def function_hits(func: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    """Return the rule names broken by one function's annotations."""
    notes = [a.annotation for a in func.args.posonlyargs + func.args.args + func.args.kwonlyargs] + [func.returns]
    texts = [annotation_text(n) for n in notes]
    hits = ["dict-any" for t in texts if DICT_ANY in t.replace("Dict", "dict")]
    hits += ["tuple-return" for t in [texts[-1]] if is_fixed_tuple(t)]
    return hits


def scan_source(source: str, name: str) -> list[str]:
    """Return `name::function::rule` for each loose shape in the source."""
    found = []
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            found += [f"{name}::{node.name}::{rule}" for rule in function_hits(node)]
    for node in tree.body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        names = [t.id for t in targets if isinstance(t, ast.Name) and t.id.isupper()]
        if names and isinstance(getattr(node, "value", None), ast.List):
            found += [f"{name}::{n}::list-constant" for n in names]
    return found


def scan(paths: list[Path], root: Path = ROOT) -> list[str]:
    """Return every loose shape under the paths (Python files only)."""
    found: list[str] = []
    for path in paths:
        for file in sorted([path] if path.is_file() else path.glob("**/*.py")):
            if "__pycache__" not in file.parts and not any(f"/{k}/" in f"/{file.as_posix()}" for k in CODE_SKIP):
                found += scan_source(file.read_text(), file.resolve().relative_to(root.resolve()).as_posix())
    return found


def main(argv: list[str]) -> int:
    """Check the paths against the baseline (see baseline.py)."""
    paths = [Path(a) for a in argv if not a.startswith("--")] or [ROOT / d for d in CODE_DIRS if d != "tests"]
    found = scan([p for p in paths if p.exists()])
    return gate("shapes", found, "--shrink" in argv, "use a data class, a tuple or a Literal")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
