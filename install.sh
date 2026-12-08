#!/usr/bin/env bash
# SpecGate installer: checks the tools, installs what it can, copies the template into the current repo, onboards it.
# Usage: curl -fsSL https://raw.githubusercontent.com/murilobellatini/SpecGate/main/install.sh | bash
#        bash install.sh [--no-onboard] [--dry-run] [copier answers, e.g. -d language=python]
# Run it inside the git repo you want to make spec-driven. It never uses sudo.
set -euo pipefail
SRC="${SPECGATE_SRC:-gh:murilobellatini/SpecGate}"
if [ -t 1 ]; then B=$'\e[34m' G=$'\e[32m' Y=$'\e[33m' R=$'\e[31m' N=$'\e[0m'; else B="" G="" Y="" R="" N=""; fi
say() { printf '%s==%s %s\n' "$B" "$N" "$*"; }
ok() { printf '  %sok%s     %s\n' "$G" "$N" "$*"; }
warn() { printf '  %swarn%s   %s\n' "$Y" "$N" "$*"; }
die() { printf '  %sfailed%s %s\n' "$R" "$N" "$*" >&2; exit 1; }

dry=0 onboard=1 pass=()
for a in "$@"; do case "$a" in --dry-run) dry=1 ;; --no-onboard) onboard=0 ;; *) pass+=("$a") ;; esac; done
run() { if [ "$dry" = 1 ]; then echo "  + $*"; else "$@"; fi; }

say "SpecGate: checking your tools"
command -v git >/dev/null || die "git is missing: install it from https://git-scm.com"
ok "git $(git --version | cut -d' ' -f3)"
git rev-parse --show-toplevel >/dev/null 2>&1 || die "run this inside a git repo (git init first)"
command -v python3 >/dev/null || die "python3 (3.10+) is missing"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' || die "python3 must be 3.10 or newer"
ok "python3 $(python3 -c 'import platform; print(platform.python_version())')"
command -v gh >/dev/null || die "gh (GitHub CLI) is missing: https://cli.github.com, then run this again"
ok "gh $(gh --version | head -1 | cut -d' ' -f3)"

say "GitHub login"
if ! gh auth status >/dev/null 2>&1; then run gh auth login; fi
if ! gh auth status 2>&1 | grep -q "project"; then warn "adding the 'project' scope for the board"; run gh auth refresh -s project; fi
ok "signed in with the project scope"

say "Copier"
if command -v copier >/dev/null; then ok "copier $(copier --version | awk '{print $NF}')"
elif command -v pipx >/dev/null; then run pipx install copier && ok "installed with pipx"
elif command -v uv >/dev/null; then run uv tool install copier && ok "installed with uv"
else run python3 -m pip install --user --quiet copier && ok "installed with pip --user (add ~/.local/bin to PATH if needed)"; fi
[ "$dry" = 1 ] || command -v copier >/dev/null || export PATH="$HOME/.local/bin:$PATH"

say "Copying the template (answer the questions)"
[ -z "$(git status --porcelain)" ] || warn "your working tree has changes: copier will ask before it overwrites a file"
run copier copy --trust "$SRC" . "${pass[@]+"${pass[@]}"}"

if [ "$onboard" = 1 ]; then
  say "Onboarding: board, columns, fields, labels, hooks"
  run python3 scripts/setup/onboard.py
  say "Installing project packages"
  run bash scripts/dev.sh setup
fi

say "Done"
echo "  1. add the repo secret BOARD_TOKEN (repo + project scopes) so CI can move cards"
echo "  2. commit on a branch:  git switch -c chore/specgate && git add -A && git commit -m 'chore: add SpecGate'"
echo "  3. tell your AI tool:   read AGENTS.md and open my first issue"
