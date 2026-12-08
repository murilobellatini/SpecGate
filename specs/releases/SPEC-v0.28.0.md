---
type: SPEC
title: SPEC v0.28.0 Agile skills and safer pushes
description: Acceptance criteria for v0.28.0.
issue: 53
version: 0.28.0
prd: PRD-v0.28.0.md
---
# SPEC v0.28.0

**Issue:** #53. **PRD:** [PRD-v0.28.0](PRD-v0.28.0.md).
**Files:** `template/.claude/skills`, `template/docs/skills.md`, `template/scripts/checks`, `template/scripts/hooks/pre-push`, `template/scripts/dev.sh`, `scripts/generators`, `docs`.

## Flow

Green is new.

```mermaid
sequenceDiagram
    actor Dev as Developer or agent
    participant Push as pre-push
    participant Cache as green_cache.py
    participant Kit as check_kit_files.py
    participant Tests as test suite
    Dev->>Push: git push
    rect rgb(210, 245, 220)
    Push->>Cache: is this code cached as green?
    alt cached
        Cache-->>Push: skip the tests
    else new code
        Push->>Tests: run, failed tests first
        Tests-->>Cache: green: record the hash
    end
    Push->>Kit: does a commit touch a kit file?
    Kit-->>Push: chore(kit) or a Kit-edit reason, else blocked
    end
```

- **AC1** The agile-delivery and reverse-engineer skills ship, are listed in `docs/skills.md` and AGENTS.md, and end with a See also line (*Test: `check_consistency.py`*)
- **AC2** The same code is cached as green after a full run, and any file change misses the cache (*Test: `test_green_cache.py`*)
- **AC3** A red run is never cached, and `SDD_FORCE_TESTS=1` ignores the cache (*Test: `test_green_cache.py`*)
- **AC4** A commit that edits a kit file needs a `Kit-edit:` reason unless it is a `chore(kit)` commit that holds only kit files (*Test: `test_kit_files.py`*)
- **AC5** The kit manifest is checked for staleness in CI (*Test: `make_kit_manifest.py --check`*)
