---
name: ship-small
type: Skill
description: Ship small releases so finished work is never stranded by a usage or token limit, each one on to production once tests pass. Use when the owner says "ship-small" or "agile delivery".
---
# ship-small: every testable slice lands

Every time a slice is testable, it lands on the test environment as a minor or patch release with a short "what to test" list. Then it goes on to production without asking again. Use it only when the owner says "ship-small" or "agile delivery". The default goes all the way to production; "INT only" stops at the test environment.

## Steps
1. **Spec first** for anything big (skill `spec`); merge the specs to `main` at once.
2. **Split** into releases that each work alone: SemVer, minor for a new feature, patch for a fix. Keep building without waiting. New asks join the open release.
3. **Test environment** after every testable slice: ship it and send the "what to test" list. Leave a note where to resume.
4. **Production** per release, once the full tests and a smoke check pass. If not, stop and say why. Keep all finished work; never cherry-pick.
5. **Say "live" only after checking it** (release output, health, version), then tell the owner.
6. **Report** in the owner's format: a bold topic, a table `What | Status` (done, failed, waiting), a **Next:** line and a short question. Include behaviour changes and what is untested.

## Finish fast
When the owner asks to finish as soon as possible:
- Keep building: push each slice and start the next, do not wait.
- Read-only helpers check finished slices in parallel.
- A second builder only for files nobody else touches, in its own worktree.
- Nothing extra: no new scope, no skipped tests.

## Environments
The repo names its own environments and deploy command in its docs; use those words, not a vendor's. If the repo has no test or production environment, ship through the release flow of the skill `close` only.

## Never
Ask again before production, except when the owner said "INT only". Call a release live on trust.

## See also
One job per skill: `build-spec` (the build steps), `close` (merge and release), `batch-build` (many cards at once), `worktree` (one folder per card).
