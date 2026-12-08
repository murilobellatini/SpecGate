---
name: reverse-engineer
type: Skill
description: Rebuild the PRD, SPEC and traceability for code that has tests but no specs. Use when a repo needs specs written after the fact, without touching its code or tests.
---
# reverse-engineer: specs from tests

The tests already say what the code does. Write that down as a short PRD and SPEC per feature, marked as reconstructed, so every criterion points at a test that exists. Production code and tests stay unchanged.

## Steps
1. **Inventory** the tests and group them by feature. `scripts/dev.sh trace` shows what is already traced.
2. **Write** for each feature a short PRD and SPEC under `specs/releases` or the repo's own folder. Each SPEC has a `Files:` line, acceptance criteria that each name an existing test, and the front matter `reconstructed: true`, so nobody mistakes it for an approved spec.
3. **Trace.** Run `scripts/dev.sh trace` to build the matrix. Fix a gap by naming the right test, never by writing new code.
4. **Review.** The owner reads the specs in chat (skill `spec`, gate 1) and says go, change or drop.

## Batches
- One issue per batch of features.
- Features that touch the same files go to one sub-agent in its own worktree (skill `worktree`, plan with `scripts/dev.sh agents`).
- Pick models with skill `pick-model`. A fine default to suggest: Opus to read the code and tests for the specs, Sonnet for the rest.

## Out of scope
New code, new tests, refactors, and fixing a bug the specs reveal. Note it as a new issue instead (skill `issue`).

## See also
One job per skill: `spec` (the format and the gate), `pick-model` (the model per agent), `worktree` (one folder per sub-agent), `issue` (one issue per batch).
