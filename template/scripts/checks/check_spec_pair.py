#!/usr/bin/env python3
"""Fail unless a pull request carries one PRD and one SPEC for the issue it closes, agreeing on issue and version.

Usage: python scripts/checks/check_spec_pair.py --text "<PR body>" --files "<files>" [--ready] [--issue-text "<body>"]
`--files` defaults to `git diff --name-only origin/main`. Rules and messages: specs/releases/SPEC-v0.15.0.md (c).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from sddconfig import CODE_DIRS, CODE_SKIP, LOGIC_DIRS  # noqa: E402

ROOT = Path.cwd() if (Path.cwd() / ".sdd" / "config.env").exists() else Path(__file__).resolve().parents[2]
CLOSING = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|refs?)\s+#(\d+)")
FILE = re.compile(r"specs/releases/(PRD|SPEC)-v(\d+\.\d+\.\d+)\.md$")
AC_LINE = re.compile(r"^- \*\*(AC[A-Z-]*[\d.]+)\*\*(.*)$", re.M)


def header(path: Path) -> dict[str, str]:
    """Read the `key: value` lines of a file's front matter."""
    text = path.read_text() if path.exists() else ""
    block = text.split("---")[1] if text.startswith("---") and text.count("---") >= 2 else ""
    return {k.strip(): v.strip() for k, _, v in (ln.partition(":") for ln in block.splitlines()) if v}


def links_missing(text: str, version: str) -> list[str]:
    """Return the pair files an issue text does not link (AC-R5.1)."""
    return [f"{k}-v{version}.md" for k in ("PRD", "SPEC") if f"{k}-v{version}.md" not in text]


def pair_files(files: list[str]) -> dict[str, list[tuple[str, str]]]:
    """Group the changed files into PRDs and SPECs as (path, version)."""
    out: dict[str, list[tuple[str, str]]] = {"PRD": [], "SPEC": []}
    for f in files:
        m = FILE.search(f)
        if m:
            out[m.group(1)].append((f, m.group(2)))
    return out


def file_problems(kind: str, path: str, version: str, issue: int | None, root: Path) -> list[str]:
    """Check one file's header against its name and the other file."""
    head, name = header(root / path), Path(path).name
    other = f"{'SPEC' if kind == 'PRD' else 'PRD'}-v{version}.md"
    bad = []
    if head.get("version") != version:
        bad.append(f"specs: {name} says version {head.get('version')}, its name says {version}")
    if head.get("spec" if kind == "PRD" else "prd") != other:
        bad.append(f"specs: {name} does not link {other}")
    elif not (root / "specs" / "releases" / other).exists():
        bad.append(f"specs: {other} does not exist")
    if issue is not None and head.get("issue") != str(issue):
        bad.append(f"specs: {name} says issue {head.get('issue')}, the PR closes #{issue}")
    return bad


def ac_problems(path: Path) -> list[str]:
    """Name every AC of a SPEC that cites no test."""
    return [
        f"specs: {a} names no test"
        for a, rest in AC_LINE.findall(path.read_text())
        if not re.search(r"\*Test:\s*`?\S", rest)
    ]


NO_CODE = ("chore", "docs", "ci", "test", "refactor", "style", "build")  # PR types that may say `No PRD: <why>`


def app_files(files: list[str]) -> list[str]:
    """Return the changed files that are the app's code: under SDD_CODE_DIRS or SDD_LOGIC_DIRS, not a kit-owned folder."""
    dirs = tuple(d.rstrip("/") + "/" for d in (*CODE_DIRS, *LOGIC_DIRS))
    skip = tuple(d.rstrip("/") + "/" for d in CODE_SKIP)
    return [f for f in files if f.startswith(dirs) and not f.startswith(skip)]


def title_type(title: str) -> str:
    """Return the Conventional Commit type of a PR title (`feat(kit)!: x` gives `feat`), or an empty string."""
    found = re.match(r"(\w+)(?:\([^)]*\))?!?:", title or "")
    return found.group(1) if found else ""


def adr_problem(text: str, files: list[str], title: str) -> list[str]:
    """A feat PR records its design choice: an ADR in the PR, or `ADR: none, <why>`."""
    if title_type(title) != "feat" or any(f.startswith("docs/adr/") for f in files):
        return []
    if re.search(r"(?im)^\s*ADR:\s*(none,\s*\S|docs/adr/\S)", text or ""):
        return []
    return ["specs: a feat PR needs an ADR in the PR, or a line `ADR: none, <why>`; decisions stay visible even when approval is skipped"]


def problems(text: str, files: list[str], root: Path, version: str, ready: bool, title: str = "") -> list[str]:
    """Return one message per broken rule; an empty list means the pair is fine."""
    if re.search(r"(?im)^\s*(?:PRD:\s*)?No PRD:\s*\S", text or ""):
        if title_type(title) in NO_CODE:
            return []  # the PR says why there is no pair (a kit update, a mechanical change)
        if title_type(title) in ("feat", "fix") and not app_files(files):
            # No app file changed, so the files decide, not the agent: the waiver also needs a Skipped line for the card.
            if re.search(r"(?im)^\s*Skipped:\s*\S", text or ""):
                return []
            return ["specs: a feat or fix PR with no app change may say `No PRD: <why>` only with a `Skipped: <what>` line"]
        return ["specs: only chore, docs, ci, test, refactor, style and build PRs may say `No PRD`. A feat or fix PR may too when it changes no app file (" + ", ".join(app_files(files)[:3]) + ") and says `Skipped:`"]
    issues = list(dict.fromkeys(int(n) for n in CLOSING.findall(text or "")))
    if len(issues) != 1:
        return ["specs: the PR must close exactly one issue (`Closes #<n>`)"]
    n, found = issues[0], pair_files(files)
    missing = [f"specs: #{n} has no {k}-v*.md in this PR" for k in ("PRD", "SPEC") if not found[k]]
    if missing:
        return missing
    # A bundle PR carries one pair per issue: take the pair of the issue the PR closes in plain words.
    prd, pv = next((f for f in found["PRD"] if header(root / f[0]).get("issue") == str(n)), found["PRD"][0])
    spec, sv = next((s for s in found["SPEC"] if s[1] == pv), found["SPEC"][0])
    if pv != sv:
        return [f"specs: {Path(prd).name} and {Path(spec).name} differ in version"]
    bad = file_problems("PRD", prd, pv, None, root) + file_problems("SPEC", spec, sv, None, root)
    ph, sh = header(root / prd).get("issue"), header(root / spec).get("issue")
    if ph != sh:
        bad.append(f"specs: PRD says issue {ph}, SPEC says issue {sh}")
    elif ph != str(n):
        bad.append(f"specs: the pair says issue {ph}, the PR closes #{n}")
    if (root / spec).exists():
        bad += ac_problems(root / spec)
    if ready and pv != version:
        bad.append(f"specs: the pair is v{pv}, VERSION is {version}")
    return bad


def main(argv: list[str]) -> int:
    """Run the check on the PR body and files; return 1 when a rule fails."""
    arg = lambda flag: argv[argv.index(flag) + 1] if flag in argv else None  # noqa: E731
    text = arg("--text") or sys.stdin.read()
    files = (arg("--files") or "").split()
    if not files:
        import subprocess

        files = subprocess.run(
            ["git", "diff", "--name-only", "origin/main"], capture_output=True, text=True, cwd=ROOT
        ).stdout.split()
    version = (ROOT / "VERSION").read_text().strip()
    title = arg("--title") or ""
    bad = problems(text, files, ROOT, version, "--ready" in argv, title) + adr_problem(text, files, title)
    issue_text = arg("--issue-text")
    if issue_text is not None and not bad:
        bad = [
            f"specs: the issue text does not link {m}"
            for m in links_missing(issue_text, pair_files(files)["PRD"][0][1])
        ]
    for message in bad:
        print(message)
    if bad:
        print(f"specs: failed, {len(bad)} problem{'s' * (len(bad) != 1)}")
        return 1
    found = pair_files(files)
    prd = found["PRD"][0][0]
    spec = next(s for s, v in found["SPEC"] if v == found["PRD"][0][1])
    count = len(AC_LINE.findall((ROOT / spec).read_text()))
    print(f"specs: ok, {Path(prd).name} and {Path(spec).name} ({count} criteria, all name a test)")
    return 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):  # help runs nothing: print the Usage block and stop
        print((__doc__ or "").strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
