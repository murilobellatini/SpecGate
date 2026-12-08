#!/usr/bin/env bash
case "${1:-}" in -h | --help) printf 'Usage: %s [args]\n' "$0"; sed -n '2,/^[^#]/{/^#/p}' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;; esac  # help runs nothing
# Point git at the versioned hooks (isolation: red tests cannot be pushed).
cd "$(git rev-parse --show-toplevel)" || exit 1
. scripts/lib/ui.sh
step install hooks
if chmod +x scripts/hooks/*; then ok "hook files are executable"; else fail "chmod scripts/hooks"; fi
# A repo that already has hooks keeps them: remember the folder, the SpecGate hooks run it after their own checks.
old="$(git config core.hooksPath 2>/dev/null)"
if [ -n "$old" ] && [ "$old" != "scripts/hooks" ]; then
  printf '%s\n' "$old" > "$(git rev-parse --git-dir)/sdd-legacy-hooks-path" && ok "earlier hooks in $old will run after the SpecGate checks"
fi
if git config core.hooksPath scripts/hooks; then ok "core.hooksPath = scripts/hooks"; else fail "git config core.hooksPath"; fi
summary
