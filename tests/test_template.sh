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
git -C "$src" checkout -qB main  # copier's mirror of a URL reads HEAD from main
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
# specgate's own pre-push: a tag-only push runs no branch check (python3 fails on purpose here)
mkdir -p "$work/nopy" "$work/tags"
printf '#!/bin/sh\nexit 1\n' >"$work/nopy/python3"; chmod +x "$work/nopy/python3"
git init -q "$work/tags"
(cd "$work/tags" && echo "refs/tags/v1 1111 refs/tags/v1 0000" | PATH="$work/nopy:$PATH" bash "$here/.githooks/pre-push") ||
  { echo "a tag-only push must pass specgate's pre-push"; exit 1; }
echo "ok: tag-only push"
# the README and docs never claim a hard lock the gates do not have
if grep -rnE "without your recorded yes fails|Checks fail a build|check that fails the (push or )?build" "$here/README.md" "$here/docs" "$here/template" "$here/scripts/generators"; then
  echo "gate claim is stronger than the gate"; exit 1
fi
# update path: a repo made from a release runs the real update_kit.py to HEAD, and the update commit passes check_kit_files.
# v0.39.0 is before the skill renames; the latest tag is the usual step.
tag="$(git -C "$src" tag --list 'v*' --merged HEAD --sort=-v:refname | sed -n 1p)"
[ -n "$tag" ] || { echo "no release tag to update from (fetch tags)"; exit 1; }
# update_kit.py points the source at GitHub: git sends that URL back to the local clone, and gh stays offline
mkdir -p "$work/nogh"; printf '#!/bin/sh\nexit 1\n' >"$work/nogh/gh"; chmod +x "$work/nogh/gh"
export XDG_CACHE_HOME="$work/cache"  # copier mirrors URLs there: keep the real cache out of the test
for from in v0.39.0 "$tag"; do
  dst="$work/update-$from"; mkdir -p "$dst"; cd "$dst"
  git init -q .
  git config user.email t@t
  git config user.name t
  copier copy --trust --defaults --vcs-ref="$from" -d project_name="Demo App" -d owner=demo -d owner_name=Demo "$src" . >/dev/null
  # the URL form: update_kit.py up to v0.41.0 leaves the tree dirty when it rewrites any other source (unit test: test_update_kit.py)
  sed -i 's|^_src_path:.*|_src_path: https://github.com/murilobellatini/SpecGate|' .copier-answers.yml
  git add -A
  git commit -qm "feat: init"
  before="$(grep '^_commit:' .copier-answers.yml)"
  PATH="$work/nogh:$PATH" GIT_CONFIG_COUNT=2 GIT_CONFIG_KEY_0="url.$src.insteadOf" GIT_CONFIG_VALUE_0=https://github.com/murilobellatini/SpecGate.git \
    GIT_CONFIG_KEY_1="url.$src.insteadOf" GIT_CONFIG_VALUE_1=https://github.com/murilobellatini/SpecGate \
    python3 scripts/setup/update_kit.py --vcs-ref HEAD >"$work/update.log" 2>&1 || { cat "$work/update.log"; exit 1; }
  git log -1 --format=%s | grep -q '^chore(kit)' || { cat "$work/update.log"; echo "update from $from did not commit"; exit 1; }
  python3 scripts/checks/check_kit_files.py --base HEAD~1 >"$work/kit.log" || { cat "$work/kit.log"; exit 1; }
  grep -q "^kit files: ok" "$work/kit.log" || { cat "$work/kit.log"; exit 1; }
  after="$(grep '^_commit:' .copier-answers.yml)"
  [ "$before" != "$after" ] || { echo "update from $from did not change _commit ($before)"; exit 1; }
  rejects="$(find . -name '*.rej' -not -path './.git/*')"
  [ -z "$rejects" ] || { echo "update from $from left rejects: $rejects"; exit 1; }
  if grep -rInE '^(<<<<<<<|>>>>>>>) ' . --exclude-dir=.git; then echo "update from $from left conflict markers"; exit 1; fi
  python3 scripts/checks/check_consistency.py
  python3 scripts/ci/releases.py check
  python3 -m pytest -q tests/sdd
  # a consumer's own skill may carry a name the kit once used
  mkdir -p .claude/skills/deliver && printf -- '---\nname: deliver\ndescription: ours\n---\n' >.claude/skills/deliver/SKILL.md
  python3 -m pytest -q tests/sdd/test_skill_names.py
  echo "ok: update from $from"
done
# the two-minute demo: blocked without a recorded yes, then passed
bash "$here/tests/test_demo.sh"
# install.sh on a company server: stops before the yes, then talks to that host only
bash "$here/tests/test_install.sh"
