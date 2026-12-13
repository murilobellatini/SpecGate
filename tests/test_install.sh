#!/usr/bin/env bash
# install.sh on a repo hosted on a company server, with fake gh and copier: it stops before it signs in or copies
# when nobody said yes, and with --data company --yes it talks to that host only, never github.com.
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
chmod +x "$work/bin/gh" "$work/bin/copier"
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
rm -rf "$work"
