"""Safe onboarding: ask where code and data may go before anything is created or sent (SPEC v0.35.0 and v0.35.1 of the kit)."""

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
    print(json.dumps({"projects": [{"number": 4, "title": "App Board", "id": "PVT_4"}] if made else []}))
elif args[:2] in (["project", "create"], ["project", "copy"]):
    open(state, "w").close()
    print("{}")
elif args[:2] == ["project", "field-list"]:
    columns = ["Backlog", "Specification", "Spec Review", "In Development", "Acceptance", "Done"]
    print(json.dumps({"fields": [{"name": "Status", "id": "S", "options": [{"name": c} for c in columns]}]}))
elif args[:2] == ["api", "graphql"]:  # FAKE_SERVER: cloud (all APIs), server (3.20+, no GraphQL view mutations), old (< 3.20)
    query = json.loads(sys.stdin.read() or "{}").get("query", "") if "--input" in args else ""
    cloud = os.environ.get("FAKE_SERVER") == "cloud"
    if "databaseId" in query:
        names = ["Title", "Status", "Created", "Updated", "Priority", "Package"]
        fields = [{"id": f"F{i}", "databaseId": i + 1, "name": n} for i, n in enumerate(names)]
        project = {"views": {"nodes": [{"id": "V1", "name": "View 1"}]}, "fields": {"nodes": fields}, "workflows": {"nodes": []}}
        print(json.dumps({"data": {"repositoryOwner": {"projectV2": project}}}))
    elif "createProjectV2Field" in query or (cloud and "mutation" in query):
        print("{}")
    else:
        print(json.dumps({"errors": [{"message": "fake"}]}))
        sys.exit(1)
elif args[:1] == ["api"] and args[-1].startswith("users/"):
    print(json.dumps({"type": "Organization"}))
elif args[:1] == ["api"] and os.environ.get("FAKE_SERVER") == "old":
    print("gh: Not Found (HTTP 404)", file=sys.stderr)
    sys.exit(1)
elif args[:1] == ["api"] and "/fields" in args[-1]:
    print(json.dumps([{"id": 1, "name": "Title"}, {"id": 2, "name": "Status"}, {"id": 3, "name": "Priority"}]))
elif args[:1] == ["api"]:
    print(json.dumps({"node_id": "PVTV_1"}))
'''


def git_repo(path: Path, remote: str) -> Path:
    """Make a git repo with an origin remote and a minimal .sdd/config.env."""
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    subprocess.run(["git", "remote", "add", "origin", remote], cwd=path, check=True)
    (path / ".sdd").mkdir()
    (path / ".sdd" / "config.env").write_text('SDD_OWNER=team\nSDD_REPO=app\nSDD_PROJECT_TITLE="App Board"\nSDD_DATA_MODE=\n')
    return path


def run_onboard(repo: Path, tmp: Path, *args: str, server: str = "server") -> tuple[subprocess.CompletedProcess[str], list[dict]]:
    """Run onboard.py in the repo with a fake gh on PATH and no terminal; return the process and every gh call."""
    (tmp / "bin").mkdir(exist_ok=True)
    (tmp / "bin" / "gh").write_text(FAKE_GH)
    (tmp / "bin" / "gh").chmod(0o755)
    log = tmp / "gh.log"
    env = {k: v for k, v in os.environ.items() if not k.startswith("SDD_") and k != "GH_HOST"}
    env.update(PATH=f"{tmp / 'bin'}:{env['PATH']}", FAKE_LOG=str(log), FAKE_SERVER=server)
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
    answers = ["no", "y", ""]  # popped from the end: Enter = company, y = the org is the company's, then no
    monkeypatch.setattr(data_check, "DATA_MODE", "")
    monkeypatch.setattr(onboard, "OWNER", "me")
    monkeypatch.setattr(onboard, "REPO_NAME", "app")
    confirm = functools.partial(data_check.confirm, interactive=True, ask=lambda _: answers.pop(), root=repo, lookup=lambda _: "Organization")
    monkeypatch.setattr(onboard.data_check, "confirm", confirm)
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


def answers_of(*replies: str):
    """Return an ask() that gives the replies in order and records each question."""
    asked: list[str] = []
    queue = list(replies)
    return asked, lambda question: asked.append(question) or queue.pop(0)


@pytest.mark.parametrize(("pushed", "delete"), [("y", True), ("n", False)])
def test_personal_owner_stops_with_steps(tmp_path: Path, monkeypatch, pushed: str, delete: bool) -> None:
    """v0.35.1 AC2: company data on a personal github.com account stops before any gh call, with numbered steps."""
    repo = git_repo(tmp_path / "r", "git@github.com:jdoe/billing.git")
    monkeypatch.setattr(data_check, "DATA_MODE", "")
    _, ask = answers_of("", pushed, "git.corp.example")
    with pytest.raises(SystemExit) as stop:
        data_check.confirm([], interactive=True, ask=ask, root=repo, lookup=lambda _: "User")
    text = str(stop.value)
    assert "1. Create an empty repo billing on git.corp.example" in text
    assert "3. gh auth login --hostname git.corp.example" in text
    assert ("gh repo delete jdoe/billing" in text) is delete
    assert "Nothing was created or sent" in text


def test_org_owner_is_asked_once(tmp_path: Path, monkeypatch) -> None:
    """v0.35.1 AC3: an organisation is asked once; yes goes on, no stops with the steps."""
    repo = git_repo(tmp_path / "r", "https://github.com/acme/app.git")
    monkeypatch.setattr(data_check, "DATA_MODE", "")
    asked, ask = answers_of("", "y", "yes")
    assert data_check.confirm([], interactive=True, ask=ask, root=repo, lookup=lambda _: "Organization").mode == "company"
    assert sum("Is acme your company's GitHub?" in q for q in asked) == 1
    _, ask = answers_of("", "n", "n", "")
    with pytest.raises(SystemExit, match="not on github.com/acme"):
        data_check.confirm([], interactive=True, ask=ask, root=repo, lookup=lambda _: "Organization")


def test_no_lookup_off_github_com(tmp_path: Path, monkeypatch) -> None:
    """v0.35.1 AC4: a company host or open mode makes no lookup on github.com."""
    monkeypatch.setattr(data_check, "DATA_MODE", "")
    lookup = lambda _: pytest.fail("no lookup expected")  # noqa: E731
    for remote in ("git@git.example.com:acme/app.git", "https://corp.ghe.com/acme/app"):
        repo = git_repo(tmp_path / remote.split("/")[-1].split(":")[0].replace(".", "-") / "r", remote)
        assert data_check.confirm(["--yes"], interactive=False, root=repo, lookup=lookup).mode == "company"
    repo = git_repo(tmp_path / "open", "https://github.com/jdoe/app.git")
    assert data_check.confirm(["--data", "open", "--yes"], interactive=False, root=repo, lookup=lookup).mode == "open"


def test_failed_lookup_asks(tmp_path: Path, monkeypatch) -> None:
    """v0.35.1 AC5: a failed lookup asks as for an organisation; with no terminal it stops."""
    repo = git_repo(tmp_path / "r", "https://github.com/acme/app.git")
    monkeypatch.setattr(data_check, "DATA_MODE", "")
    asked, ask = answers_of("", "y", "yes")
    data_check.confirm([], interactive=True, ask=ask, root=repo, lookup=lambda _: "")
    assert any("Is acme your company's GitHub?" in q for q in asked)
    with pytest.raises(SystemExit, match="If you pushed it already: gh repo delete acme/app"):
        data_check.confirm(["--data", "company", "--yes"], interactive=False, root=repo, lookup=lambda _: "")


@pytest.mark.parametrize(
    ("host", "server", "expect"),
    [
        ("corp.ghe.com", "cloud", "view deleted: View 1"),
        ("git.example.com", "server", "delete View 1 by hand"),
        ("git.example.com", "old", "4. In Board, set Column by: Status"),
    ],
)
def test_enterprise_hosts_run_on_their_own_host(tmp_path: Path, host: str, server: str, expect: str) -> None:
    """v0.35.1 AC6, AC7: Enterprise Cloud, Server 3.20+ and an older Server: every call goes to the repo's host,
    the board is created (never copied), and views are built or the manual steps print. Fake gh only."""
    repo = git_repo(tmp_path / "r", f"git@{host}:team/app.git")
    done, calls = run_onboard(repo, tmp_path, "--data", "company", "--yes", server=server)
    assert done.returncode == 0, done.stdout + done.stderr
    assert {c["host"] for c in calls} == {host}
    assert not [c for c in calls if c["args"][:2] == ["project", "copy"] or any("github.com" in a for a in c["args"])]
    assert expect in done.stdout
    posts = [c["args"][3] for c in calls if c["args"][:3] == ["api", "-X", "POST"]]
    assert posts == ["orgs/team/projectsV2/4/views"] * (1 if server == "old" else 2)  # old: the first post is refused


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
