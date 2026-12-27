#!/usr/bin/env bash
# The demo shows blocked, then passed, and fails when the real gate stops blocking.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
bash "$here/scripts/demo/run.sh" >"$work/demo.log" 2>&1 || { cat "$work/demo.log"; exit 1; }
[ "$(grep -E '^(BLOCKED|PASSED)$' "$work/demo.log" | tr '\n' ' ')" = "BLOCKED PASSED " ] || { cat "$work/demo.log"; echo "demo: not blocked then passed"; exit 1; }
grep -q "DEMO DATA" "$work/demo.log"
# a broken copy of the kit: the approval check accepts everything
cp -r "$here/template/scripts" "$work/kit"
sed -i 's|^\(def check(comments.*\)$|\1\n    return ""|' "$work/kit/checks/approvals.py"
if DEMO_KIT="$work/kit" bash "$here/scripts/demo/run.sh" >"$work/broken.log" 2>&1; then
  cat "$work/broken.log"; echo "demo: passed with a broken gate"; exit 1
fi
grep -q "DEMO FAILED: the check passed with no recorded yes" "$work/broken.log" || { cat "$work/broken.log"; exit 1; }
echo "ok: demo"
