#!/usr/bin/env bash
# The one command for everything: setup, checks, tests, board and gates. Hooks, CI and skills call it too.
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

# row <command> <text>: one aligned line of the help.
row() { printf '  %s%-36s%s %s\n' "$C_G" "$1" "$C_0" "$2"; }
# group <title>: a heading of the help.
group() { printf '\n%s%s%s\n' "$C_B" "$1" "$C_0"; }

usage() {
  printf '%s%s%s  spec-driven development, one command\n' "$C_B" "${SDD_PROJECT_TITLE:-SpecGate}" "$C_0"
  printf 'Usage: scripts/dev.sh <command> [args]\n'
  group "Start"
  row "setup" "install the project packages"
  row "onboard [--ruleset]" "create the board, columns, fields, labels, hooks"
  row "update [--vcs-ref TAG]" "bring a new kit version in on a branch; a clash opens a Critical issue"
  row "hooks" "install the git hooks you chose"
  row "agents [\"task: files\" ...]" "plan sub-agents from the In Development cards: cards that share files become one agent"
  row "postmerge [--no-issue]" "check the post-merge steps work; a failure opens one Critical issue"
  group "Quality"
  row "check [lint|types|trace]" "lint, types, code rules, banners, traceability"
  row "test [args]" "run the SDD script tests and your project tests; code that already passed is skipped (SDD_FORCE_TESTS=1 runs them)"
  group "Specs and docs"
  row "trace [--check]" "write docs/traceability.md; --check fails on a criterion with no test"
  row "version [--fix]" "check every version mention matches VERSION; --fix rewrites them"
  row "context \"topic\"" "related ADRs, PRDs and SPECs: read before you advise or open an issue"
  row "headers" "list every markdown file with its type and title (read this before opening files)"
  row "kitfiles [--base REF]" "fail when a commit edits a kit file with no chore(kit) update or Kit-edit: reason"
  row "docs" "check docs are small and in the owner's style"
  row "banners [--check]" "write the README banners and brand hero, or fail when one is stale"
  group "Board"
  row "board start \"T\" --body T --estimate E --prd P --spec S" "open the issue, write the estimate, move it to In Development, in one go"
  row "branch" "rename this branch so its prefix fits the VERSION bump (feat for minor, fix for patch)"
  row "board move N \"Column\" --note T --prd P --spec S --pr N --file F" "move a card and comment why, with links high to low; --skipped T flags it"
  row "board effort estimate|actual N T | report" "estimate before, actual after, and the ratio per card"
  row "board field N \"Field\" \"value\"" "fill one board field; a card moves on only with its fields filled"
  row "board clean [--dry-run]" "delete finished branches, local and on GitHub"
  row "board report \"Title\" --body T" "tell SpecGate about a kit problem or idea (skill kit-feedback)"
  row "board pr" "open the draft pull request of this branch if it has none"
  row "board limits" "GitHub API calls left and when they reset (see the FAQ on rate limits)"
  row "board skipped" "how many cards skipped a step (the Skipped field), and which"
  row "board sync [--dry-run]" "move cards after merges, post the standard comments"
  row "release" "no GitHub Actions: tag and publish the release of main on this machine"
  row "board queue [--enqueue N]" "merge the next green pull request, in order"
  row "board models" "fill the Spec model and Build model fields"
  row "board new \"Title\" --body T" "new backlog issue: searches all issues first, then reopen, extend or create"
  group "Writing"
  row "write issue|comment|pr|release" "check a text against the owner's style (skill write-short)"
  group "Gates"
  row "gate go --issue N" "card is in In Development and approved (per gate mode)"
  row "gate approve N --gate 1|2 --quote T" "record the owner's yes and move the card (chat mode)"
  row "gate verify N" "does the approval still match the spec?"
  row "gate close | open" "closed issues sit in Acceptance; open checks have an owner"
  group "Other"
  row "python <args>" "run Python inside the project venv"
  printf '\nSettings: .sdd/config.env   Rules: CONSTITUTION.md   Agents: AGENTS.md\n'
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
      sr shapes "$PY" scripts/checks/check_shapes.py
    fi
    sr "no copies, no dead code" "$PY" scripts/checks/check_dry.py
    sr "legacy names" "$PY" scripts/checks/check_code.py legacy
    sr banners "$PY" scripts/generators/make_banners.py --check
    sr "brand hero" "$PY" scripts/generators/make_brand_hero.py --check
    sr docs "$PY" scripts/checks/check_docs.py
    sr versions "$PY" scripts/checks/check_versions.py
    sr adr "$PY" scripts/checks/check_adr.py
    sr consistency "$PY" scripts/checks/check_consistency.py
    sr "okf headers" "$PY" scripts/checks/check_okf.py
    sr "outside links" "$PY" scripts/checks/check_external.py
    sr mocks "$PY" scripts/checks/check_mock.py
  fi
  if [ "$what" = all ] || [ "$what" = types ]; then shell_cmd types "${SDD_TYPES_CMD:-}"; fi
  if [ "$what" = trace ] || { [ "$what" = all ] && [ "${SDD_TRACEABILITY:-}" = true ]; }; then
    SR_LAST=1 sr "traceability" "$PY" scripts/checks/trace_report.py --check
  fi
  summary
}

test_all() {
  step test
  if [ "${DEV_DRY:-0}" != 1 ] && "$PY" scripts/checks/green_cache.py hit; then
    echo "tests: green for this code, skipped (SDD_FORCE_TESTS=1 runs them)"
    return
  fi
  SR_LAST=1 sr "sdd scripts" "$PY" -m pytest -q --ff tests/sdd
  if [ -n "${SDD_TEST_CMD:-}" ]; then SR_LAST=1 sr tests bash -c "$SDD_TEST_CMD $*"; fi
  # Only a fully green run is cached; a red one never is.
  if summary; then go "$PY" scripts/checks/green_cache.py mark; else return 1; fi
}

board() {
  local sub="${1:-}"; [ $# -gt 0 ] && shift
  case "$sub" in
    sync) go "$PY" scripts/board/sync_board.py "$@" ;;
    field) go "$PY" scripts/board/fields.py set "$@" ;;
    report) go "$PY" scripts/board/report_kit.py "$@" ;;
    clean) go "$PY" scripts/board/clean_branches.py "$@" ;;
    pr) go "$PY" scripts/board/open_pr.py ;;
    queue) go "$PY" scripts/board/merge_queue.py "$@" ;;
    models) go "$PY" scripts/board/set_models.py "$@" ;;
    new) go "$PY" scripts/board/new_issue.py "$@" ;;
    effort) go "$PY" scripts/board/effort.py "$@" ;;
    limits) go gh api rate_limit --jq '.resources|"graphql: \(.graphql.remaining) of \(.graphql.limit) left, resets \(.graphql.reset|strftime("%H:%M:%S")) UTC\ncore:    \(.core.remaining) of \(.core.limit) left"' ;;
    start) go "$PY" scripts/board/start_card.py "$@" ;;
    move) go "$PY" scripts/board/transition.py "$@" ;;
    skipped) go "$PY" scripts/board/flag_skipped.py report ;;
    *) usage >&2; exit 2 ;;
  esac
}

gate() {
  local sub="${1:-}"; [ $# -gt 0 ] && shift
  case "$sub" in
    go|close|open) go "$PY" scripts/checks/gates.py "$sub" "$@" ;;
    approve|verify) go "$PY" scripts/checks/approvals.py "$sub" "$@" ;;
    *) usage >&2; exit 2 ;;
  esac
}

cmd="${1:-}"
[ $# -gt 0 ] && shift
case "$cmd" in
  setup) go bash -c "${SDD_SETUP_CMD:-true}" ;;
  update) go "$PY" scripts/setup/update_kit.py "$@" ;;
  onboard) go "$PY" scripts/setup/onboard.py "$@" ;;
  hooks) go bash scripts/hooks/install-hooks.sh ;;
  agents) go "$PY" scripts/agent/plan_agents.py "$@" ;;
  postmerge) go "$PY" scripts/setup/check_post_merge.py "$@" ;;
  test) test_all "$@" ;;
  check) check "$@" ;;
  trace) go "$PY" scripts/checks/trace_report.py "$@" ;;
  banners) go "$PY" scripts/generators/make_banners.py "$@" && go "$PY" scripts/generators/make_brand_hero.py "$@" ;;
  board) board "$@" ;;
  gate) gate "$@" ;;
  branch) b="$(git branch --show-current)"; n="$("$PY" scripts/checks/check_semver.py --branch "$b" --suggest)"; if [ "$n" = "$b" ]; then echo "branch $b already fits"; else git branch -m "$n" && echo "branch $b -> $n"; fi ;;
  release) go "$PY" scripts/ci/releases.py tag --apply ;;
  version) go "$PY" scripts/checks/check_versions.py "$@" ;;
  context) go "$PY" scripts/checks/context.py "$@" ;;
  headers) go "$PY" scripts/checks/check_okf.py --list ;;
  docs) go "$PY" scripts/checks/check_docs.py "$@" ;;
  kitfiles) go "$PY" scripts/checks/check_kit_files.py "$@" ;;
  write) go "$PY" scripts/checks/check_writing.py "$@" ;;
  python) exec "$PY" "$@" ;;
  -h|--help|help|"") usage ;;
  *) usage >&2; exit 2 ;;
esac
