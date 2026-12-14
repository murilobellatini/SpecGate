---
type: SPEC
title: SPEC v0.38.0 Send reports without GitHub
description: Acceptance criteria for v0.38.0.
issue: 85
version: 0.38.0
prd: PRD-v0.38.0.md
---
# SPEC v0.38.0

**Issue:** #85. **PRD:** [PRD-v0.38.0](PRD-v0.38.0.md).
**Files:** `template/`, `.github/workflows/writing-style.yml`, `docs/`, `specs/`, `README.md`, `CHANGELOG.md`, `VERSION`.

## Mock

The same preview, ending with: `Goes to SpecGate's owner, who reads it before it is public. Send it?` After the yes: `Sent.`

## Flow

Green is new.

```mermaid
sequenceDiagram
    actor User
    participant Tool as board report
    participant Form as web form
    Tool-->>User: scrubbed preview and code
    User->>Tool: yes
    rect rgb(210, 245, 220)
    Tool->>Form: post problem, use case, contact
    end
```

## Test strategy

Offline pytest with a fake post. One live send by hand.

## Acceptance criteria

- **AC1** Given no GitHub sign-in, then nothing is posted before the code, and the code posts once (*Test: `test_report_kit.py::test_signed_out_sends_to_the_form_after_a_yes`*)
- **AC2** Given a company repo, then nothing is posted (*Test: `test_report_kit.py::test_company_repo_sends_nothing`*)
- **AC3** Given a user report, then the writing check skips it (*Test: manual read*)
