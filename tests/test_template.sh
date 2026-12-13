#!/usr/bin/env bash
# Generate a sample project from the template and run its own checks, for each language.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
for lang in python typescript other; do
  mode=chat; [ "$lang" = typescript ] && mode=manual; [ "$lang" = other ] && mode=off
  dst="$work/$lang"; mkdir -p "$dst"; cd "$dst"
  git init -q . && git config user.email t@t && git config user.name t
  copier copy --trust --defaults --vcs-ref=HEAD -d project_name="Demo App" -d owner=demo -d owner_name=Demo -d language="$lang" -d gate_mode="$mode" "$here" . >/dev/null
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
  echo "ok: $lang"
done
# Actions off: no workflow files, the setting is written, and the kit still checks itself
dst="$work/noactions"; mkdir -p "$dst"; cd "$dst"
git init -q . && git config user.email t@t && git config user.name t
copier copy --trust --defaults --vcs-ref=HEAD -d project_name="Demo App" -d owner=demo -d owner_name=Demo -d github_actions=false "$here" . >/dev/null
[ ! -e .github/workflows/ci.yml ] && [ ! -e .github/workflows/release.yml ] || { echo "workflow files must not exist with Actions off"; exit 1; }
grep -q "^SDD_GITHUB_ACTIONS=false" .sdd/config.env
grep -q "SDD_GITHUB_ACTIONS=false" scripts/hooks/pre-push
[ -e "$work/python/.github/workflows/ci.yml" ] && grep -q "^SDD_GITHUB_ACTIONS=true" "$work/python/.sdd/config.env"
git add -A && git commit -qm "feat: init" && python3 scripts/checks/check_consistency.py && echo "ok: actions off"
# update path: change the answers file's template, run copier update, expect no failure
cd "$work/python" && git add -A && git commit -qm "chore: checks" && copier update --trust --defaults --skip-answered --vcs-ref=HEAD >/dev/null && echo "ok: update"
# install.sh on a company server: stops before the yes, then talks to that host only
bash "$here/tests/test_install.sh"
