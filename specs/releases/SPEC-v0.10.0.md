---
type: SPEC
title: SPEC v0.10.0 Records, trail and visibility
description: Acceptance criteria for the move trail, the build gate and the decision record checks.
---
# SPEC v0.10.0

**Issue:** #12. **PRD:** [PRD-v0.10.0](PRD-v0.10.0.md).

- **AC1** A commit that names no issue, or an issue not in In Development, is refused (`test_track_gate_is_in_development_even_with_a_skip`).
- **AC2** A card move with no comment is refused (`test_every_move_needs_a_comment`).
- **AC3** An issue that ignores a related ADR, PRD or SPEC is refused (`test_context_finds_decisions_and_issue_must_cite`).
- **AC4** A skip sets the Skipped pill (`test_skipped_pill_and_share`).
