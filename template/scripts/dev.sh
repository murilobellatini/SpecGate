#!/usr/bin/env bash
# The one place for the commands people run: setup, test, check, banners. CI, hooks and skills call this.
# Usage: scripts/dev.sh <command> [args]     DEV_DRY=1 prints the commands instead of running them.
# Project commands (lint, types, test) come from .sdd/config.env, filled in at onboarding.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-}"
# A new git worktree has no .venv: use its own, else the main checkout's, else python3.
main_root="$(cd "$(git rev-parse --git-common-dir)/.." && pwd)"
if [ -z "$PY" ]; then
  PY=python3
  for d in . "$main_root"; do [ -x "$d/.venv/bin/python" ] && { PY="$d/.venv/bin/python"; break; }; done
fi
[ -f .sdd/config.env ] && { set -a; . .sdd/config.env; set +a; }

. scripts/lib/ui.sh

go() { if [ "${DEV_DRY:-0}" = 1 ]; then echo "+ $*"; else "$@"; fi; }

usage() {
  cat <<'USAGE'
Usage: scripts/dev.sh <command> [args]

  setup               Install the project's packages (SDD_SETUP_CMD)
  test [args]         Run the tests (SDD_TEST_CMD) and the SDD script tests
  check [lint|types]  Run lint and type checks (SDD_LINT_CMD, SDD_TYPES_CMD) and the code rules
  banners [--check]   Write the README banners, or fail when one is stale
  python <args>       Run Python inside the project venv
USAGE
}

# sr <name> <command...>: one step, one line. A dry run prints the command; a failure shows the output.
sr() {
  local name=$1 out; shift
  if [ "${DEV_DRY:-0}" = 1 ]; then echo "+ $*"; ok "$name"; return; fi
  if out=$("$@" 2>&1); then ok "$name${SR_LAST:+: $(tail -n1 <<<"$out")}"; else fail "$name"; sed 's/^/          /' <<<"$out" | tail -n 30; fi
}

# shell_cmd <name> <command string>: run a configured command; empty means this project has none.
shell_cmd() {
  if [ -z "${2:-}" ]; then warn "$1: no command set in .sdd/config.env"; return; fi
  sr "$1" bash -c "$2"
}

check() {
  local what="${1:-all}"
  step check
  if [ "$what" = all ] || [ "$what" = lint ]; then
    shell_cmd lint "${SDD_LINT_CMD:-}"
    if [ "${SDD_LANGUAGE:-}" = python ]; then
      sr docstrings "$PY" scripts/checks/check_code.py docstrings
      sr nesting "$PY" scripts/checks/check_code.py nesting
    fi
    sr "legacy names" "$PY" scripts/checks/check_code.py legacy
    sr banners "$PY" scripts/generators/make_banners.py --check
  fi
  if [ "$what" = all ] || [ "$what" = types ]; then shell_cmd types "${SDD_TYPES_CMD:-}"; fi
  summary
}

test_all() {
  step test
  SR_LAST=1 sr "sdd scripts" "$PY" -m pytest -q tests/sdd
  if [ -n "${SDD_TEST_CMD:-}" ]; then SR_LAST=1 sr tests bash -c "$SDD_TEST_CMD $*"; fi
  summary
}

cmd="${1:-}"
[ $# -gt 0 ] && shift
case "$cmd" in
  setup) go bash -c "${SDD_SETUP_CMD:-true}" ;;
  test) test_all "$@" ;;
  check) check "$@" ;;
  banners) go "$PY" scripts/generators/make_banners.py "$@" ;;
  python) exec "$PY" "$@" ;;
  -h|--help|help) usage ;;
  *) usage >&2; exit 2 ;;
esac
