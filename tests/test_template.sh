#!/usr/bin/env bash
# Generate a sample project from the template and run its own checks, for each language.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
# A clone is the template source: copier cannot update from a dirty repo, so local changes are committed there.
src="$work/src"
git clone -q "$here" "$src"
git -C "$src" config user.email t@t
git -C "$src" config user.name t
git --git-dir="$src/.git" --work-tree="$here" add -A
git -C "$src" commit -qm "test: working tree" --allow-empty
git -C "$src" reset -q --hard
# the plugin lists exactly five skills, all present
python3 - "$here" <<'PY'
import json, pathlib, sys
root = pathlib.Path(sys.argv[1])
[plugin] = json.loads((root / ".claude-plugin/marketplace.json").read_text())["plugins"]
assert sorted(plugin["skills"]) == ["./ai-manifest", "./bold-review", "./decide", "./mock", "./spec"], plugin["skills"]
assert all((root / plugin["source"] / s / "SKILL.md").is_file() for s in plugin["skills"])
print("ok: plugin")
PY
for lang in python typescript other; do
  mode=chat; [ "$lang" = typescript ] && mode=manual; [ "$lang" = other ] && mode=off
  dst="$work/$lang"; mkdir -p "$dst"; cd "$dst"
  git init -q . && git config user.email t@t && git config user.name t
  copier copy --trust --defaults --vcs-ref=HEAD -d project_name="Demo App" -d owner=demo -d owner_name=Demo -d language="$lang" -d gate_mode="$mode" "$src" . >/dev/null
  git add -A && git commit -qm "feat: init"
  grep -rIl '\[\[ \|\[% ' . --exclude-dir=.git && { echo "unrendered placeholder in $lang"; exit 1; } || true
  grep -q "^SDD_GATE_MODE=$mode" .sdd/config.env
  # Python tooling files (plain names in the template) exist only for Python
  for f in ruff.toml mypy.ini pytest.ini requirements-dev.txt; do
    if [ "$lang" = python ]; then [ -f "$f" ] || { echo "missing $f in python"; exit 1; }; else [ ! -e "$f" ] || { echo "$f must not exist in $lang"; exit 1; }; fi
  done
  python3 scripts/generators/make_banners.py --check
  python3 scripts/ci/releases.py check
  python3 scripts/checks/check_docs.py
  python3 scripts/checks/check_versions.py
  python3 scripts/checks/check_okf.py
  python3 scripts/checks/check_consistency.py
  # the first local run writes the baselines (CI refuses to, so unset it here)
  env -u CI python3 scripts/checks/check_shapes.py
  env -u CI python3 scripts/checks/check_code.py docstrings
  env -u CI python3 scripts/checks/check_code.py nesting
  python3 scripts/checks/check_external.py
  python3 -m pytest -q tests/sdd
  python3 scripts/checks/trace_report.py --check
  bash scripts/dev.sh help | grep -q "^Gates" || grep -q Gates <(bash scripts/dev.sh help)
  grep -q "^SDD_HOOKS=pre-commit,commit-msg,pre-push,post-merge" .sdd/config.env
  grep -q "^SDD_TRACEABILITY=true" .sdd/config.env
  grep -q "^## How it works today" specs/SPEC.md
  echo "ok: $lang"
done
# Actions off: no workflow files, the setting is written, and the kit still checks itself
dst="$work/noactions"; mkdir -p "$dst"; cd "$dst"
git init -q . && git config user.email t@t && git config user.name t
copier copy --trust --defaults --vcs-ref=HEAD -d project_name="Demo App" -d owner=demo -d owner_name=Demo -d github_actions=false "$src" . >/dev/null
[ ! -e .github/workflows/ci.yml ] && [ ! -e .github/workflows/release.yml ] || { echo "workflow files must not exist with Actions off"; exit 1; }
grep -q "^SDD_GITHUB_ACTIONS=false" .sdd/config.env
grep -q "SDD_GITHUB_ACTIONS=false" scripts/hooks/pre-push
[ -e "$work/python/.github/workflows/ci.yml" ]
grep -q "^SDD_GITHUB_ACTIONS=true" "$work/python/.sdd/config.env"
git add -A
git commit -qm "feat: init"
python3 scripts/checks/check_consistency.py
echo "ok: actions off"
# update path: a repo made from the latest release tag updates to HEAD without conflicts
tag="$(git -C "$src" tag --list 'v*' --merged HEAD --sort=-v:refname | sed -n 1p)"
[ -n "$tag" ] || { echo "no release tag to update from (fetch tags)"; exit 1; }
dst="$work/update"; mkdir -p "$dst"; cd "$dst"
git init -q .
git config user.email t@t
git config user.name t
copier copy --trust --defaults --vcs-ref="$tag" -d project_name="Demo App" -d owner=demo -d owner_name=Demo "$src" . >/dev/null
git add -A
git commit -qm "feat: init"
before="$(grep '^_commit:' .copier-answers.yml)"
copier update --trust --defaults --skip-answered --vcs-ref=HEAD >/dev/null
after="$(grep '^_commit:' .copier-answers.yml)"
[ "$before" != "$after" ] || { echo "update from $tag did not change _commit ($before)"; exit 1; }
rejects="$(find . -name '*.rej' -not -path './.git/*')"
[ -z "$rejects" ] || { echo "update from $tag left rejects: $rejects"; exit 1; }
if grep -rInE '^(<<<<<<<|>>>>>>>) ' . --exclude-dir=.git; then echo "update from $tag left conflict markers"; exit 1; fi
python3 scripts/checks/check_consistency.py
python3 scripts/ci/releases.py check
python3 -m pytest -q tests/sdd
echo "ok: update from $tag"
# install.sh on a company server: stops before the yes, then talks to that host only
bash "$here/tests/test_install.sh"
