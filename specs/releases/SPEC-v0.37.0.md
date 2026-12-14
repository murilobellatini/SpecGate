---
type: SPEC
title: SPEC v0.37.0 User reports
description: Acceptance criteria for v0.37.0.
issue: 82
version: 0.37.0
prd: PRD-v0.37.0.md
---
# SPEC v0.37.0

**Issue:** #82. **PRD:** [PRD-v0.37.0](PRD-v0.37.0.md).
**Files:** `template/`, `.github/workflows/user-report.yml`, `docs/`, `specs/`, `README.md`, `CHANGELOG.md`, `VERSION`.

## Mock

The agent, once per session at most:

```text
Agent: The release check failed on a backup tag. That looks like a SpecGate bug. Want me to draft a report? You see it before it goes.
You:   yes
```

The tool's preview, which the agent shows:

```text
Release fails on a backup tag

release stops with ValueError. Expected: skip it.
Use case: Releasing a repo with old tags
---
Kit: v0.37.0 | language: python

Public, under your GitHub name. Send it?
(agent: only after the user's yes, add --approve 3f9a1c2e)
```

A `Removed: ...` line shows only when something was removed. No GitHub sign-in: the text and the web form link. Company repo: the text and `Ask your owner before sharing this.`

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor User
    participant Tool as board report
    participant Repo as SpecGate repo
    participant Board as public board
    rect rgb(210, 245, 220)
    Tool-->>User: scrubbed preview and code
    User->>Tool: yes, --approve code
    end
    rect rgb(255, 243, 205)
    Tool->>Repo: create issue
    end
    rect rgb(210, 245, 220)
    Repo->>Board: workflow adds label and card
    User->>Repo: web form, published after the owner's tick
    end
```

## Test strategy

Offline pytest with a fake `gh`. The form script and the live board are checked by hand.

## Acceptance criteria

- **AC1** Given no `--approve`, then nothing is sent or searched, and the preview with a code prints (*Test: `test_report_kit.py::test_preview_sends_nothing`*)
- **AC2** Given a code for other text, then nothing is sent (*Test: `test_report_kit.py::test_changed_text_needs_a_new_yes`*)
- **AC3** Given emails, home paths, IPs, links, keys or the repo's own names, then they are replaced (*Test: `test_report_kit.py::test_private_info_is_removed`*)
- **AC4** Given a company repo, then nothing is sent and no form link shows; with no `gh` sign-in the form link shows (*Test: `test_report_kit.py::test_closed_or_signed_out_sends_nothing`*)
- **AC5** Given a security problem, then it is refused with the private link (*Test: `test_report_kit.py::test_security_stays_private`*)
- **AC6** The skill and constitution offer a report and forbid `--approve` without the user's yes; the form posts only scrubbed problem and use case, only after the owner's tick (*Test: manual read*)
