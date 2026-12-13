#!/usr/bin/env bash
# install.sh on a repo hosted on a company server, with fake gh and copier: it stops before it signs in or copies
# when nobody said yes, and with --data company --yes it talks to that host only, never github.com. Company data on a
# personal github.com account stops with numbered steps (a fake curl answers the one public lookup).
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
mkdir -p "$work/bin" "$work/repo"
cat >"$work/bin/gh" <<'EOF'
#!/usr/bin/env bash
echo "GH_HOST=${GH_HOST:-} $*" >>"$FAKE_LOG"
case "$*" in --version) echo "gh version 2.0.0 (fake)" ;; "auth status"*) echo "Token scopes: 'project', 'repo'" ;; esac
EOF
printf '#!/usr/bin/env bash\necho "copier $*" >>"$FAKE_LOG"\n' >"$work/bin/copier"
cat >"$work/bin/curl" <<'EOF'
#!/usr/bin/env bash
echo "curl $*" >>"$FAKE_LOG"
printf '{"login": "x", "type": "%s"}' "${FAKE_TYPE:-User}"
EOF
chmod +x "$work/bin/gh" "$work/bin/copier" "$work/bin/curl"
cd "$work/repo" && git init -q . && git remote add origin git@git.example.com:team/app.git
export PATH="$work/bin:$PATH" FAKE_LOG="$work/log"
detach() { if command -v setsid >/dev/null; then setsid -w "$@"; else "$@"; fi; }  # no terminal, like an AI agent

: >"$FAKE_LOG"
if detach bash "$here/install.sh" --no-onboard </dev/null >"$work/out" 2>&1; then echo "install.sh must stop with no yes and no terminal"; exit 1; fi
grep -q "nothing was created or sent" "$work/out" || { cat "$work/out"; echo "no stop message"; exit 1; }
! grep -v -- "--version" "$FAKE_LOG" | grep -q . || { cat "$FAKE_LOG"; echo "gh or copier ran before the yes"; exit 1; }
echo "ok: install stops before the yes"

: >"$FAKE_LOG"
detach bash "$here/install.sh" --no-onboard --data open --yes </dev/null >"$work/out" 2>&1 || { cat "$work/out"; exit 1; }
grep -q "auth status --hostname git.example.com" "$FAKE_LOG" || { cat "$FAKE_LOG"; echo "no login check on the company host"; exit 1; }
grep -q "Company mode" "$work/out" || { cat "$work/out"; echo "a company host must stay in company mode"; exit 1; }
! grep "^GH_HOST" "$FAKE_LOG" | grep -q "github.com" || { cat "$FAKE_LOG"; echo "a gh call named github.com"; exit 1; }
echo "ok: install talks to the company host only"

: >"$FAKE_LOG"
git remote set-url origin https://corp.ghe.com/team/app.git
detach bash "$here/install.sh" --no-onboard --data company --yes </dev/null >"$work/out" 2>&1 || { cat "$work/out"; exit 1; }
grep -q "auth status --hostname corp.ghe.com" "$FAKE_LOG" || { cat "$FAKE_LOG"; echo "Enterprise Cloud: no login check on its host"; exit 1; }
! grep -q "^curl" "$FAKE_LOG" || { cat "$FAKE_LOG"; echo "Enterprise Cloud: no lookup on github.com"; exit 1; }
echo "ok: Enterprise Cloud (ghe.com) stays on its host"

: >"$FAKE_LOG"
git remote set-url origin git@github.com:jdoe/billing.git
if FAKE_TYPE=User detach bash "$here/install.sh" --no-onboard --data company --yes </dev/null >"$work/out" 2>&1; then cat "$work/out"; echo "a personal account must stop"; exit 1; fi
grep -q "1. Create an empty repo billing on <your company GitHub>" "$work/out" || { cat "$work/out"; echo "no numbered steps"; exit 1; }
grep -q "If you pushed it already: gh repo delete jdoe/billing" "$work/out" || { cat "$work/out"; echo "no delete step"; exit 1; }
! grep -v -e "--version" -e "^curl .*api.github.com/users/jdoe" "$FAKE_LOG" | grep -q . || { cat "$FAKE_LOG"; echo "gh or copier ran before the stop"; exit 1; }
echo "ok: company data on a personal github.com account stops with steps"

: >"$FAKE_LOG"
FAKE_TYPE=Organization detach bash "$here/install.sh" --no-onboard --data company --yes </dev/null >"$work/out" 2>&1 || { cat "$work/out"; echo "an organisation goes on"; exit 1; }
grep -q "copier copy" "$FAKE_LOG" || { cat "$FAKE_LOG"; echo "no copy for an organisation"; exit 1; }
echo "ok: an organisation on github.com goes on"
rm -rf "$work"
