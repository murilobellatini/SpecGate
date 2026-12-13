"""Safe onboarding: ask where code and data may go before anything is created or sent (SPEC v0.35.0 of the kit)."""

import functools
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

root = Path(__file__).resolve().parents[2]
for folder in ("setup", "lib", "board", "checks"):
    sys.path.insert(0, str(root / "scripts" / folder))
import data_check  # noqa: E402
import onboard  # noqa: E402

COMPANY = "git.example.com"
FAKE_GH = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({"host": os.environ.get("GH_HOST", ""), "args": args}) + "\n")
state = os.environ["FAKE_LOG"] + ".made"
if args[:2] == ["project", "list"]:
    made = os.path.exists(state)
    print(json.dumps({"projects": [{"number": 4, "title": "App Board"}] if made else []}))
elif args[:2] in (["project", "create"], ["project", "copy"]):
    open(state, "w").close()
    print("{}")
elif args[:2] == ["project", "field-list"]:
    columns = ["Backlog", "Specification", "Spec Review", "In Development", "Acceptance", "Done"]
    print(json.dumps({"fields": [{"name": "Status", "id": "S", "options": [{"name": c} for c in columns]}]}))
elif args[:2] == ["api", "graphql"]:
    print(json.dumps({"errors": [{"message": "fake"}]}))
    sys.exit(1)
'''


def git_repo(path: Path, remote: str) -> Path:
    """Make a git repo with an origin remote and a minimal .sdd/config.env."""
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    subprocess.run(["git", "remote", "add", "origin", remote], cwd=path, check=True)
    (path / ".sdd").mkdir()
    (path / ".sdd" / "config.env").write_text('SDD_OWNER=team\nSDD_REPO=app\nSDD_PROJECT_TITLE="App Board"\nSDD_DATA_MODE=\n')
    return path


def run_onboard(repo: Path, tmp: Path, *args: str) -> tuple[subprocess.CompletedProcess[str], list[dict]]:
    """Run onboard.py in the repo with a fake gh on PATH and no terminal; return the process and every gh call."""
    (tmp / "bin").mkdir(exist_ok=True)
    (tmp / "bin" / "gh").write_text(FAKE_GH)
    (tmp / "bin" / "gh").chmod(0o755)
    log = tmp / "gh.log"
    env = {k: v for k, v in os.environ.items() if not k.startswith("SDD_") and k != "GH_HOST"}
    env.update(PATH=f"{tmp / 'bin'}:{env['PATH']}", FAKE_LOG=str(log))
    done = subprocess.run([sys.executable, str(root / "scripts/setup/onboard.py"), *args], cwd=repo, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    calls = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    return done, calls


@pytest.mark.parametrize(
    ("remote", "host"),
    [
        ("https://github.com/me/app.git", "github.com"),
        ("git@git.example.com:team/app.git", COMPANY),
        ("ssh://git@Git.Example.com:2222/team/app.git", COMPANY),
        ("https://user@corp.ghe.com/team/app", "corp.ghe.com"),
    ],
)
def test_host_from_remote(tmp_path: Path, remote: str, host: str) -> None:
    """AC4: the host is read from https, scp and ssh remotes."""
    assert data_check.remote_host(git_repo(tmp_path / "r", remote)) == host


def test_company_hosts_force_company() -> None:
    """AC4: ghe.com and own servers are company hosts; there, --data open still means company."""
    assert data_check.host_kind("github.com") == "public"
    assert data_check.host_kind("corp.ghe.com") == "enterprise-cloud"
    assert data_check.host_kind(COMPANY) == "server"
    assert data_check.pick_mode(["--data", "open"], "server", False, input) == "company"
    assert data_check.pick_mode([], "public", True, lambda _: "") == "company"
    assert data_check.pick_mode([], "public", True, lambda _: "n") == "open"


def test_no_stops_before_any_gh_call(tmp_path: Path, monkeypatch) -> None:
    """AC1: onboarding asks the double check and stops on no, before it calls gh."""
    repo = git_repo(tmp_path / "r", "https://github.com/me/app.git")
    answers = ["no", ""]  # popped from the end: Enter = company, then no
    monkeypatch.setattr(data_check, "DATA_MODE", "")
    monkeypatch.setattr(onboard, "OWNER", "me")
    monkeypatch.setattr(onboard, "REPO_NAME", "app")
    monkeypatch.setattr(onboard.data_check, "confirm", functools.partial(data_check.confirm, interactive=True, ask=lambda _: answers.pop(), root=repo))
    calls: list[tuple] = []
    monkeypatch.setattr(onboard, "gh", lambda *a, **k: calls.append(a) or "")
    with pytest.raises(SystemExit, match="nothing was created or sent"):
        onboard.main([])
    assert calls == []


def test_no_terminal_stops(tmp_path: Path) -> None:
    """AC2: with no terminal and no --data/--yes, onboarding stops before any gh call and says how to go on."""
    done, calls = run_onboard(git_repo(tmp_path / "r", "https://github.com/me/app.git"), tmp_path)
    assert done.returncode != 0
    assert "--data company --yes" in done.stderr
    assert calls == []


def test_company_server_sends_nothing_to_github_com(tmp_path: Path) -> None:
    """AC3: a repo on a company server: every gh call goes to that host, none names github.com or the public board."""
    repo = git_repo(tmp_path / "r", f"git@{COMPANY}:team/app.git")
    done, calls = run_onboard(repo, tmp_path, "--data", "company", "--yes")
    assert done.returncode == 0, done.stdout + done.stderr
    assert calls and {c["host"] for c in calls} == {COMPANY}
    assert not [c for c in calls if any("github.com" in a or "murilobellatini" in a for a in c["args"])]
    assert ["project", "create"] in [c["args"][:2] for c in calls]
    config = (repo / ".sdd" / "config.env").read_text()
    assert "SDD_DATA_MODE=company" in config and f"SDD_GH_HOST={COMPANY}" in config


def test_company_mode_copies_no_public_board(monkeypatch) -> None:
    """AC5: company mode, or no answer yet, never copies the public kit board; open mode does; an own board stays."""
    monkeypatch.setattr(onboard, "TEMPLATE_BOARD", "")
    assert onboard.pick_template([], "company") is None
    assert onboard.pick_template([], "") is None
    assert onboard.pick_template(["--template-board", "murilobellatini/2"], "company") is None
    assert onboard.pick_template([], "open") == ("murilobellatini", "2")
    assert onboard.pick_template(["--template-board", "team/7"], "company") == ("team", "7")


def test_report_sends_nothing_unless_open(monkeypatch, capsys) -> None:
    """AC5: kit feedback goes to the public SpecGate repo only in open mode."""
    import report_kit  # noqa: PLC0415

    monkeypatch.setattr(report_kit.subprocess, "run", lambda *a, **k: pytest.fail("gh must not run"))
    for mode in ("", "company"):
        monkeypatch.setattr(report_kit, "DATA_MODE", mode)
        assert report_kit.main(["Title", "--body", "Body"]) == 1
    assert "nothing goes to the public SpecGate repo" in capsys.readouterr().out


def test_links_use_the_repo_host(monkeypatch) -> None:
    """AC7: SDD_GH_HOST points links and gh at the company host."""
    env = {**os.environ, "SDD_GH_HOST": COMPANY}
    env.pop("GH_HOST", None)
    code = "import os, sddconfig; print(sddconfig.WEB, os.environ.get('GH_HOST'))"
    out = subprocess.run([sys.executable, "-c", code], cwd=root / "scripts" / "lib", env=env, capture_output=True, text=True).stdout
    assert out.split() == [f"https://{COMPANY}", COMPANY]
    import transition  # noqa: PLC0415

    monkeypatch.setattr(transition, "WEB", f"https://{COMPANY}")
    assert f"https://{COMPANY}/team/app/pull/3" in transition.links_line("team/app", "abc", "", "", "3", [])
