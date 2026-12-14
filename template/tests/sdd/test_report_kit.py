"""Reports to SpecGate: private info is removed and nothing is sent without the code of that exact text. No network."""

import contextlib
import subprocess
import sys
import urllib.parse
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "board"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "lib"))
import report_kit as rk  # noqa: E402

ARGS = ["Release fails", "--body", "It stops with ValueError", "--use-case", "Old tags"]


@pytest.fixture
def calls(monkeypatch) -> list[list[str]]:
    """An open, signed-in repo whose gh only records what it is asked."""
    seen: list[list[str]] = []

    def fake(args, **kwargs):
        if args[0] == "gh":
            seen.append(args)
        return subprocess.CompletedProcess(args, 0, "", "")

    monkeypatch.setattr(rk.subprocess, "run", fake)
    monkeypatch.setattr(rk, "DATA_MODE", "open")
    monkeypatch.setattr(rk, "signed_in", lambda: True)
    return seen


def test_preview_sends_nothing(calls, capsys) -> None:
    """Without --approve gh is never asked to search or create."""
    assert rk.main(ARGS) == 0
    assert calls == [] and "--approve" in capsys.readouterr().out


def test_changed_text_needs_a_new_yes(calls, capsys) -> None:
    """The code of one text does not send another; the right code sends."""
    rk.main(ARGS)
    code = capsys.readouterr().out.split("--approve ")[1][:8]
    rk.main(["Release fails", "--body", "Other text", "--approve", code])
    assert calls == []
    rk.main([*ARGS, "--approve", code])
    assert [c[2] for c in calls] == ["list", "create"]


def test_private_info_is_removed() -> None:
    """Emails, links, paths, addresses, keys and the repo's names are replaced."""
    text = "ann@corp.example https://git.corp.example/x /home/ann/app 10.0.0.7 ghp_abcdefgh12345678 in Billing"
    clean, removed = rk.scrub(text, ["billing"])
    assert clean == "[email] [link] [path] [address] [key] in [name]"
    assert removed == ["email", "link", "path", "address", "key", "name"]


def test_company_repo_sends_nothing(calls, capsys, monkeypatch) -> None:
    """A company repo gets no code and no form link."""
    monkeypatch.setattr(rk, "DATA_MODE", "company")
    assert rk.main(ARGS) == 1
    out = capsys.readouterr().out
    assert rk.FORM_URL not in out and "--approve" not in out


def test_signed_out_sends_to_the_form_after_a_yes(calls, capsys, monkeypatch) -> None:
    """With no GitHub sign-in nothing is posted before the code; the code posts once to the form."""
    posted: list[dict] = []

    def fake(url, data, timeout):
        posted.append(urllib.parse.parse_qs(data.decode()))
        return contextlib.nullcontext()

    monkeypatch.setattr(rk.urllib.request, "urlopen", fake)
    monkeypatch.setattr(rk, "signed_in", lambda: False)
    args = [*ARGS, "--contact", "ann@corp.example"]
    assert rk.main(args) == 0
    code = capsys.readouterr().out.split("--approve ")[1][:8]
    assert posted == []
    assert rk.main([*args, "--approve", code]) == 0
    problem, use_case, contact = (posted[0][field][0] for field in rk.FORM_FIELDS)
    assert problem.startswith("Release fails") and use_case == "Old tags" and contact == "ann@corp.example"
    assert len(posted) == 1 and calls == []


def test_security_stays_private(calls, capsys) -> None:
    """A security problem is refused with the private link."""
    assert rk.main(["Hole", "--body", "a vulnerability"]) == 1
    assert "security/advisories" in capsys.readouterr().out and calls == []
