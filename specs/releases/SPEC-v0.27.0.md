---
type: SPEC
title: SPEC v0.27.0 New architecture and loop visuals
description: Acceptance criteria for v0.27.0.
issue: 46
version: 0.27.0
prd: PRD-v0.27.0.md
---
# SPEC v0.27.0

**Issue:** #46. **PRD:** [PRD-v0.27.0](PRD-v0.27.0.md).
**Files:** `scripts/generators`, `docs/assets/diagrams`, `README.md`, `docs`.

## Flow

Green is new.

```mermaid
sequenceDiagram
    actor Dev as Maintainer
    participant Gen as make_diagrams.py
    participant Svg as docs/assets/diagrams
    participant CI as CI
    Dev->>Gen: run the generator
    rect rgb(210, 245, 220)
    Gen->>Svg: write architecture.svg and delivery-loop.svg
    end
    Dev->>CI: push
    rect rgb(210, 245, 220)
    CI->>Gen: --check
    Gen-->>CI: current, or the stale files
    end
```

- **AC1** The generator writes both SVGs with no background, and `--check` fails on a stale file (*Test: `make_diagrams.py --check` in CI*)
- **AC2** The loop shows six steps, each with a YOU or AI pin, and the gates 0, 1 and 2 (*Test: manual*)
- **AC3** The loop shows what green looks like: criterion, test, release (*Test: manual*)
- **AC4** The README and the docs show both visuals (*Test: `check_links.py`*)
