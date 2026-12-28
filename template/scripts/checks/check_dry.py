#!/usr/bin/env python3
"""No copied code, no dead code, no huge files: any language, old findings on a baseline that only shrinks.

Usage: python scripts/checks/check_dry.py [copies|helpers|orphans|dead|length] [--shrink]   no name: all of them
  copies   the same SDD_DRY_WINDOW code lines (default 8) appear twice
  helpers  the same one-line function body in two files (a second copy of a small helper)
  orphans  a code file whose name no other file mentions
  dead     a defined name that appears nowhere else
  length   a file longer than SDD_MAX_LINES lines (default 300); an old long file may not grow by another 100
Settings in .sdd/config.env: SDD_DRY_EXT (extensions read), SDD_DRY_SKIP (path prefixes left alone),
SDD_DRY_ENTRY (file names that need no mention). A new language is one extension, plus its keyword in DEFINITION.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline import gate  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import _CFG  # noqa: E402

EXTENSIONS = tuple(_CFG.get("SDD_DRY_EXT", ".py .js .ts .jsx .tsx .css .go .rs .java .kt .swift .rb").split())
SKIP = tuple(_CFG.get("SDD_DRY_SKIP", "scripts/ tests/ docs/ specs/ .claude/").split())
ENTRY = tuple(_CFG.get("SDD_DRY_ENTRY", "__init__.py __main__.py conftest.py main.py index.js sw.js").split())
WINDOW = int(_CFG.get("SDD_DRY_WINDOW", "8"))
MAX_LINES = int(_CFG.get("SDD_MAX_LINES", "300"))
STEP = 100
DEFINITION = re.compile(
    r"^\s*(?:export\s+(?:default\s+)?|pub\s+|public\s+)?(?:async\s+)?"
    r"(?:function|class|def|fn|func|fun|const)\s+([A-Za-z_]\w{2,})",
    re.M,
)
# A one-line arrow function; another language is one more pattern here.
ONE_LINER = re.compile(r"^[ \t]*(?:export )?const \w+ = (?:\([^\n]*?\)|\w+) => ([^\n{][^\n]{20,});$", re.M)
NOISE = re.compile(r"^\s*(?:$|//|#|/\*|\*|import\b|from\b|[\]\)\}>;,]+\s*$)")


def tracked() -> list[str]:
    """Return every tracked file that still exists."""
    done = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True)
    return [f for f in done.stdout.splitlines() if Path(f).is_file()]


def read(files: list[str]) -> dict[str, str]:
    """Return the text of each file, skipping binary ones."""
    texts = {}
    for name in files:
        data = Path(name).read_bytes()
        if b"\0" not in data:
            texts[name] = data.decode("utf-8", errors="ignore")
    return texts


def is_code(name: str) -> bool:
    """True for a file whose extension is checked and whose folder is not skipped."""
    return name.endswith(EXTENSIONS) and not name.startswith(SKIP)


def meaningful(text: str) -> list[str]:
    """Return the lines that carry logic: no blanks, comments, imports or closing brackets."""
    return [line.strip() for line in text.splitlines() if not NOISE.match(line)]


def copies(code: dict[str, str], _all: dict[str, str]) -> list[str]:
    """Return one key per repeated block: the files it is in."""
    seen: dict[str, str] = {}
    found = []
    for name, text in sorted(code.items()):
        lines = meaningful(text)
        start = 0
        while start + WINDOW <= len(lines):
            block = "\n".join(lines[start : start + WINDOW])
            first = seen.setdefault(block, f"{name}:{start}")
            repeated = first != f"{name}:{start}"
            if repeated:
                found.append(f"{first.rsplit(':', 1)[0]} = {name}")
            start += WINDOW if repeated else 1
    return found


def helpers(code: dict[str, str], _all: dict[str, str]) -> list[str]:
    """Return 'first = second' for each one-line function body written again in another file."""
    first: dict[str, str] = {}
    found = []
    for name, text in sorted(code.items()):
        for body in ONE_LINER.findall(text):
            owner = first.setdefault(re.sub(r"/\*.*?\*/ *", "", body), name)
            if owner != name:
                found.append(f"{owner} = {name}")
    return found


def orphans(code: dict[str, str], every: dict[str, str]) -> list[str]:
    """Return the code files that no other file mentions by name or module name."""
    found = []
    for name in code:
        path = PurePosixPath(name)
        if path.name in ENTRY or path.name.startswith("test_"):
            continue
        word = path.stem if path.suffix == ".py" else path.name
        mention = re.compile(rf"(?<![\w-]){re.escape(word)}(?![\w-])")
        if not any(mention.search(text) for other, text in every.items() if other != name):
            found.append(name)
    return found


def dead(code: dict[str, str], every: dict[str, str]) -> list[str]:
    """Return 'file::name' for each definition whose name occurs only where it is defined."""
    words = Counter(word for text in every.values() for word in re.findall(r"[A-Za-z_]\w+", text))
    return [
        f"{name}::{found}"
        for name, text in code.items()
        for found in DEFINITION.findall(text)
        if words[found] == 1 and not found.startswith(("test_", "do_", "__"))
    ]


def length(code: dict[str, str], _all: dict[str, str]) -> list[str]:
    """Return a long file once per started STEP lines over the limit, so it cannot quietly keep growing."""
    return [name for name, text in code.items() for _ in range(-(-(len(text.splitlines()) - MAX_LINES) // STEP))]


RULES = {
    "copies": (copies, "move the shared part to one place"),
    "helpers": (helpers, "import the shared helper instead"),
    "orphans": (orphans, "delete the file or use it"),
    "dead": (dead, "delete it or use it"),
    "length": (length, f"split it, limit {MAX_LINES} lines"),
}


def is_test(name: str) -> bool:
    """True for a file under a tests folder or named like a test."""
    return "tests" in PurePosixPath(name).parts[:-1] or PurePosixPath(name).name.startswith("test_")


def run(rule: str, shrink: bool) -> int:
    """Run one rule against its baseline. Tests may mention a name (dead) but are not checked themselves."""
    find, hint = RULES[rule]
    text = read([f for f in tracked() if not f.startswith((".sdd/", "docs/", "specs/")) and not f.endswith(".md")])
    code = {name: body for name, body in text.items() if is_code(name) and not is_test(name)}
    every = text if rule == "dead" else {name: body for name, body in text.items() if not is_test(name)}
    return gate(rule, find(code, every), shrink, hint)


def main(argv: list[str]) -> int:
    """Run the named rule, or all of them; return 1 when any fails."""
    names = [a for a in argv if not a.startswith("--")]
    if "-h" in argv or "--help" in argv or any(n not in RULES for n in names):
        print(__doc__)
        return 0 if "-h" in argv or "--help" in argv else 2
    return max([run(rule, "--shrink" in argv) for rule in names or RULES])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
