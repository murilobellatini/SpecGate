---
type: SPEC
title: SPEC v0.31.0 Run every gate without GitHub Actions
description: Acceptance criteria for v0.31.0.
issue: 58
version: 0.31.0
prd: PRD-v0.31.0.md
---
# SPEC v0.31.0

**Issue:** #58. **PRD:** [PRD-v0.31.0](PRD-v0.31.0.md).
**Files:** `copier.yml`, `template/.sdd/config.env.jinja`, `template/scripts/lib/sddconfig.py`, `template/scripts/hooks/pre-push`, `template/scripts/hooks/post-merge`, `template/scripts/board/merge_queue.py`, `template/scripts/ci/releases.py`, `template/scripts/dev.sh`, `template/tests/sdd/test_local_gates.py`, `docs/faq.md`.

## Flow

Green is new, yellow is changed.

```mermaid
sequenceDiagram
    actor Owner
    participant Push as pre-push hook
    participant Queue as merge_queue.py
    participant Post as post-merge hook
    participant Rel as releases.py
    rect rgb(255, 245, 190)
    Owner->>Push: git push
    end
    rect rgb(210, 245, 220)
    Push->>Push: PR text, title, links, close gate, version, secrets
    end
    Owner->>Queue: dev.sh board queue
    rect rgb(255, 245, 190)
    Queue->>Queue: no checks counts as green
    end
    Queue-->>Owner: squash-merged
    Owner->>Post: git pull on main
    rect rgb(210, 245, 220)
    Post->>Rel: tag --apply
    Rel-->>Owner: tag and GitHub release made here
    end
```

- **AC1** `github_actions=false` copies no workflow file; `true` copies them all (*Test: `tests/test_template.sh`*)
- **AC2** `SDD_GITHUB_ACTIONS` is written to `.sdd/config.env`, true when absent (*Test: `tests/test_template.sh`*)
- **AC3** Off: an empty check list is green for the merge queue; on: it is pending (*Test: `test_local_gates.py`*)
- **AC4** Off: a tag is followed by a release made with `gh`, never a workflow run (*Test: `test_local_gates.py`*)
- **AC5** On: the tag still starts `release.yml` (*Test: `test_local_gates.py`*)
- **AC6** Off: pre-push runs the pull request text, title, link, close gate, version and secret checks (*Test: `tests/test_template.sh`*)
