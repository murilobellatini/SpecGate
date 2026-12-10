#!/usr/bin/env python3
"""A clickable mock follows the kit's mock template: the same page engine, only the data block differs.

Usage: python scripts/checks/check_mock.py [file.html ...]     default: every .html under docs/mocks
The template is `.claude/skills/mock/template.html`. A mock passes when (1) everything outside its `j-data` block and its <title> equals the
template, (2) the data block is JSON with title, brand, heading, why, journeys and steps, (3) every step has journey, label, tip and
new, and one tap target (`data-tap`) in `new`. Open `<mock>.html#test` in a browser to walk it; the title then says TEST OK or TEST FAIL.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path.cwd() if (Path.cwd() / ".sdd" / "config.env").exists() else Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / ".claude" / "skills" / "mock" / "template.html"
DATA = re.compile(r'(<script type="application/json" id="j-data">)(.*?)(</script>)', re.S)
TITLE = re.compile(r"<title>.*?</title>", re.S)
KEYS = ("title", "brand", "heading", "why", "journeys", "steps")
STEP_KEYS = ("journey", "label", "tip", "new")


def engine(html: str) -> str:
    """Return the page without its data block and title: what must equal the template."""
    return TITLE.sub("<title></title>", DATA.sub(r"\1\3", html, count=1), count=1)


def problems(html: str, template: str) -> list[str]:
    """Return what is wrong with one mock, or an empty list."""
    found = DATA.search(html)
    if not found:
        return ["no data block: copy the template and fill in its data, do not write the page by hand"]
    if engine(html) != engine(template):
        return ["the page engine differs from the template: change the data block only"]
    try:
        spec = json.loads(found.group(2))
    except json.JSONDecodeError as err:
        return [f"the data block is not JSON: {err}"]
    out = [f"data has no '{k}'" for k in KEYS if not spec.get(k)]
    for i, step in enumerate(spec.get("steps") or [], 1):
        out += [f"step {i} has no '{k}'" for k in STEP_KEYS if not step.get(k)]
        taps = str(step.get("new", "")).count("data-tap")
        out += [f"step {i}: 'new' needs exactly one data-tap target, found {taps}"] if taps != 1 else []
    return out


def main(argv: list[str]) -> int:
    """Check the given files, or every html under docs/mocks; return 1 when one breaks the rule."""
    files = [Path(a) for a in argv] or sorted((ROOT / "docs" / "mocks").glob("**/*.html"))
    if not files:
        print("mocks: none")
        return 0
    if not TEMPLATE.exists():
        print(f"mocks: no template at {TEMPLATE.relative_to(ROOT)}")
        return 1
    template = TEMPLATE.read_text(encoding="utf-8")
    bad = 0
    for file in files:
        found = problems(file.read_text(encoding="utf-8"), template)
        bad += bool(found)
        for line in found:
            print(f"mocks: {file}: {line}")
    print(f"mocks: {'failed' if bad else 'ok'}, {len(files)} checked")
    return 1 if bad else 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
