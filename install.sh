#!/usr/bin/env bash
# SpecGate installer: checks the tools, installs what it can, copies the template into the current repo, onboards it.
# Usage: curl -fsSL https://raw.githubusercontent.com/murilobellatini/SpecGate/main/install.sh | bash
#        bash install.sh [--no-onboard] [--dry-run] [--data company|open --yes] [copier answers, e.g. -d language=python]
# Run it inside the git repo you want to make spec-driven. It never uses sudo.
# Before it signs in or copies anything it asks whether this is a company repo and shows what goes where (docs/install.md).
# Company data on a personal github.com account stops here with steps to move it to the company GitHub.
# No terminal (an AI agent): pass --data and --yes after the owner said yes, else it stops.
set -euo pipefail
SRC="${SPECGATE_SRC:-gh:murilobellatini/SpecGate}"
if [ -t 1 ]; then B=$'\e[34m' G=$'\e[32m' Y=$'\e[33m' R=$'\e[31m' N=$'\e[0m'; else B="" G="" Y="" R="" N=""; fi
say() { printf '%s==%s %s\n' "$B" "$N" "$*"; }
ok() { printf '  %sok%s     %s\n' "$G" "$N" "$*"; }
warn() { printf '  %swarn%s   %s\n' "$Y" "$N" "$*"; }
die() { printf '  %sfailed%s %s\n' "$R" "$N" "$*" >&2; exit 1; }

dry=0 onboard=1 pass=() data="" yes=0 next=""
for a in "$@"; do
  if [ "$next" = data ]; then data="$a"; next=""; continue; fi
  case "$a" in --dry-run) dry=1 ;; --no-onboard) onboard=0 ;; --data) next=data ;; --yes) yes=1 ;; *) pass+=("$a") ;; esac
done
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

say "Where your code and data go"
url="$(git remote get-url origin 2>/dev/null || true)"
host="$(printf '%s' "$url" | sed -E 's#^[a-z+]+://##; s#^[^@/]*@##; s#[:/].*##' | tr 'A-Z' 'a-z')"
host="${host:-github.com}"
tty=0; { : </dev/tty; } 2>/dev/null && tty=1
ask() { local reply=""; [ "$tty" = 1 ] && read -r -p "  $1" reply </dev/tty; printf '%s' "$reply"; }
echo "  Your repo lives on $host."
case "$data" in ""|company|open) ;; *) die "--data must be company or open" ;; esac
if [ "$host" != github.com ]; then data=company
elif [ -z "$data" ] && [ "$tty" = 1 ]; then case "$(ask 'Company or confidential repo? [Y/n] ')" in n|N|no|No) data=open ;; *) data=company ;; esac
fi
data="${data:-company}"
guide() {  # company data on a personal github.com account: numbered steps to the company GitHub, then stop
  local co="${3:-<your company GitHub>}" n=5
  printf '\n  Company data belongs on your company GitHub, not on github.com/%s. Nothing was created or sent.\n' "$1"
  printf '    1. Create an empty repo %s on %s\n    2. git remote set-url origin https://%s/YOUR-ORG/%s.git\n' "$2" "$co" "$co" "$2"
  printf '    3. gh auth login --hostname %s\n    4. git push -u origin --all\n' "$co"
  case "$4" in yes) printf '    5. gh repo delete %s/%s     (you pushed it already: delete the personal copy)\n' "$1" "$2"; n=6 ;;
    unknown) printf '    5. If you pushed it already: gh repo delete %s/%s\n' "$1" "$2"; n=6 ;; esac
  printf '    %s. Run the installer again\n' "$n"; exit 1
}
if [ "$host" = github.com ] && [ "$data" = company ] && { [ "$yes" = 1 ] || [ "$tty" = 1 ]; }; then
  owner="$(printf '%s' "$url" | sed -E 's#\.git$##; s#/$##' | awk -F'[/:]' '{print $(NF-1)}')"; name="$(basename "${url%.git}")"
  kind="$(curl -fsS --max-time 5 "https://api.github.com/users/$owner" 2>/dev/null | sed -nE 's/.*"type": *"([A-Za-z]+)".*/\1/p' | head -1 || true)"
  case "$kind" in User) what="a personal account" ;; Organization) what="an organisation" ;; *) what="not known" ;; esac
  echo "  github.com/$owner is $what (one public lookup: api.github.com/users/$owner)."
  if [ "$kind" = Organization ] && [ "$tty" != 1 ]; then echo "  Taken as your company's organisation: $owner."
  elif [ "$kind" != User ] && [ "$tty" = 1 ] && case "$(ask "Is $owner your company's GitHub? [y/N] ")" in y|Y|yes|Yes) true ;; *) false ;; esac; then :
  elif [ "$tty" = 1 ]; then
    case "$(ask 'Did you push this repo to github.com already? [y/N] ')" in y|Y|yes|Yes) pushed=yes ;; *) pushed=no ;; esac
    guide "$owner" "$name" "$(ask 'Your company GitHub address (Enter if unknown): ')" "$pushed"
  else guide "$owner" "$name" "" unknown; fi
fi
echo "  SpecGate sends data only to $host: board, issues, labels, pull requests, checks."
echo "  Ask your company first about: your AI tool (it sends your code to its provider), GitHub Actions and the secret BOARD_TOKEN,"
echo "  and downloads from github.com (this kit, nothing of yours is sent; a mirror avoids it: SPECGATE_SRC)."
if [ "$data" = company ]; then echo "  Company mode: no kit feedback to the public SpecGate repo, nothing made public."
else echo "  Open mode: kit feedback may go to the public SpecGate repo."; fi
echo "  The board is built by code on $host, never copied."
if [ "$yes" != 1 ]; then
  hint="--data $data --yes"; [ "$host" = github.com ] && hint="--data company --yes (or --data open --yes for a personal or open source repo)"
  [ -f "$0" ] || hint="curl ... | bash -s -- $hint"
  [ "$tty" = 1 ] || die "stopped, nothing was created or sent. Ask the owner, then run again with $hint"
  case "$(ask 'Go ahead? Type yes: ')" in y|Y|yes|Yes|YES) ;; *) die "stopped, nothing was created or sent" ;; esac
fi
ok "$data mode on $host"

say "GitHub login"
if ! gh auth status --hostname "$host" >/dev/null 2>&1; then run gh auth login --hostname "$host"; fi
if ! gh auth status --hostname "$host" 2>&1 | grep -q "project"; then warn "adding the 'project' scope for the board"; run gh auth refresh --hostname "$host" -s project; fi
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
  run env GH_HOST="$host" python3 scripts/setup/onboard.py --data "$data" --yes
  say "Installing project packages"
  run bash scripts/dev.sh setup
fi

say "Done"
echo "  1. add the repo secret BOARD_TOKEN (repo + project scopes) so CI can move cards"
echo "  2. commit on a branch:  git switch -c chore/specgate && git add -A && git commit -m 'chore: add SpecGate'"
echo "  3. tell your AI tool:   read AGENTS.md and open my first issue"
