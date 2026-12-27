#!/usr/bin/env bash
# The two-minute demo: the real build check refuses work with no recorded yes, the yes is recorded, the check passes.
# Offline: GitHub is faked, all data is made up, everything happens in a new temporary folder.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
kit="${DEMO_KIT:-$(cd "$here/../.." && pwd)/template/scripts}"  # DEMO_KIT: the test points it at a broken copy
tmp="$(mktemp -d)"
mkdir -p "$tmp/bin" "$tmp/app/.sdd" "$tmp/app/specs/releases"
printf '#!/bin/sh\nexec python3 "%s" "$@"\n' "$here/fake_gh.py" >"$tmp/bin/gh"
chmod +x "$tmp/bin/gh"
cat >"$tmp/app/.sdd/config.env" <<'CFG'
SDD_OWNER=demo
SDD_REPO=demo-app
SDD_PROJECT_NUMBER=1
SDD_GATE_MODE=chat
CFG
printf '# PRD: dark mode\n\n**Issue:** #1. The shop page gets a dark mode.\n' >"$tmp/app/specs/releases/PRD-v0.1.0.md"
printf '{"status": "In Development", "comments": []}' >"$tmp/state.json"
cd "$tmp/app"

# A clean environment: none of your SDD_ settings, tokens or gh login reach the demo.
kit_run() {
  env -i PATH="$tmp/bin:$PATH" HOME="$tmp" TMPDIR="$tmp" DEMO_STATE="$tmp/state.json" PYTHONDONTWRITEBYTECODE=1 python3 "$kit/$1" "${@:2}"
}
show() { printf '\n$ %s\n' "$*"; }
fail() { echo "DEMO FAILED: $*"; exit 1; }

echo "SpecGate demo. DEMO DATA: a made-up repo, issue and owner. GitHub is faked, nothing leaves your machine."
echo
echo "Issue #1 'Add a dark mode' has a spec. The agent put the card in In Development. Nobody said yes."

echo
echo "1. The build check, before the yes"
show "python3 scripts/checks/gates.py go --issue 1"
if out="$(kit_run checks/gates.py go --issue 1 2>&1)"; then
  echo "$out"; fail "the check passed with no recorded yes"
fi
echo "$out"
grep -q "no gate 1 approval" <<<"$out" || fail "the check failed for another reason"
echo "BLOCKED"

echo
echo "2. The owner says in chat: \"yes, build the dark mode\". The agent records it."
show 'python3 scripts/checks/approvals.py approve 1 --gate 1 --quote "yes, build the dark mode"'
kit_run checks/approvals.py approve 1 --gate 1 --quote "yes, build the dark mode" || fail "the yes was not recorded"
echo "The comment now on issue #1:"
python3 -c 'import json, sys; print("  " + json.load(open(sys.argv[1]))["comments"][-1].splitlines()[-1])' "$tmp/state.json"

echo
echo "3. The same check, after the yes"
show "python3 scripts/checks/gates.py go --issue 1"
kit_run checks/gates.py go --issue 1 || fail "the check still fails after the yes"
echo "PASSED"

echo
echo "This is not a lock: by default the agent asks and records your yes itself,"
echo "and a 'Skipped: <why>' line in a pull request passes the check, flagged. Hard lock: docs/gate-modes.md"
echo "Demo files are in $tmp"
