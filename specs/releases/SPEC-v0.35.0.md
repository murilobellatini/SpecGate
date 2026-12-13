---
type: SPEC
title: SPEC v0.35.0 Safe onboarding for company repos
description: Acceptance criteria for v0.35.0.
issue: 75
version: 0.35.0
prd: PRD-v0.35.0.md
---
# SPEC v0.35.0

**Issue:** #75. **PRD:** [PRD-v0.35.0](PRD-v0.35.0.md).
**Files:** `template/scripts/setup/data_check.py`, `template/scripts/setup/onboard.py`, `template/scripts/lib/sddconfig.py`, `template/scripts/board/report_kit.py`, `template/scripts/board/sync_board.py`, `template/scripts/board/transition.py`, `template/scripts/ci/releases.py`, `template/scripts/checks/check_external.py`, `template/scripts/setup/update_kit.py`, `template/.sdd/config.env.jinja`, `template/tests/sdd/test_data_check.py`, `install.sh`, `tests/test_install.sh`, `docs/install.md`.

## Mock

What a first-time user sees on a repo hosted on a company server:

```text
Where your code and data go
  Your repo lives on git.example.com (your own GitHub server).
  Company or confidential repo? [Y/n]

SpecGate sends data only to git.example.com: board, issues, labels, pull requests, checks.
Ask your company before you use these:
  - your AI tool: it reads your code and sends it to its provider
  - GitHub Actions and the secret BOARD_TOKEN: they run and live on git.example.com
  - downloads from github.com: the kit and its updates, nothing of yours is sent (or use a mirror: SPECGATE_SRC)
  - outside links in the docs (marked ↗): opened only when someone clicks
Company mode: no public board copy, no kit feedback to the public SpecGate repo, nothing made public.

Go ahead? Type yes:
```

With no terminal (an AI agent), the same text ends with: `Stopped, nothing was created or sent. Ask the owner, then run again with --data company --yes`.

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Owner
    participant On as onboard.py
    participant Check as data_check.py
    participant Host as git host
    rect rgb(210, 245, 220)
    Owner->>On: onboard
    On->>Check: confirm(argv)
    Check->>Check: host from origin, company or open
    Check-->>Owner: what goes where, which needs approval
    Owner-->>Check: yes (or --data and --yes)
    Check->>Check: save SDD_DATA_MODE, SDD_GH_HOST
    end
    rect rgb(255, 243, 205)
    On->>Host: board (public copy only in open mode), fields, labels
    end
```

- **AC1** Onboarding asks the double check and stops on no, before any `gh` call (*Test: `test_data_check.py`*)
- **AC2** No terminal and no `--data`/`--yes`: it stops before any `gh` call and says how to go on (*Test: `test_data_check.py`*)
- **AC3** A repo on a company server: every `gh` call goes to that host, nothing names github.com or the public board (*Test: `test_data_check.py`*)
- **AC4** The host is read from https, scp and ssh remotes; `*.ghe.com` and own servers are company hosts and force company mode (*Test: `test_data_check.py`*)
- **AC5** Company mode, or no choice yet: no public board copy and `report_kit.py` sends nothing (*Test: `test_data_check.py`*)
- **AC6** `install.sh` on a company server with no terminal stops before it signs in or copies; with `--data company --yes` it signs in to that host only (*Test: `tests/test_install.sh`*)
- **AC7** Links in comments and release notes use the repo's host (*Test: `test_data_check.py`*)
