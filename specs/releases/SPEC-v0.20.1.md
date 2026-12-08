---
type: SPEC
title: SPEC v0.20.1 Fix YAML in front matter
description: Acceptance criteria for v0.20.1.
issue: 30
version: 0.20.1
prd: PRD-v0.20.1.md
---
# SPEC v0.20.1

**Issue:** #30. **PRD:** [PRD-v0.20.1](PRD-v0.20.1.md).

## Flow

```mermaid
sequenceDiagram
    actor Dev
    participant Okf as check_okf
    participant File as markdown file
    Dev->>Okf: push
    Okf->>File: read front matter
    Okf-->>Dev: value with a colon, not quoted: refused
    Dev->>Okf: --fix
    Okf->>File: wrap the value in quotes
```

- **AC1** A front matter value holding `: ` without quotes is refused (*Test: `test_okf_refuses_unquoted_colons_and_fixes_them`*)
- **AC2** `--fix` quotes it and the file then passes (*Test: `test_okf_refuses_unquoted_colons_and_fixes_them`*)
