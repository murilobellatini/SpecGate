---
name: verify
type: Skill
description: "Check built code against its acceptance criteria: where the code is, run its test, verdict met, not met or cannot tell. Advisory and read-only. Use after a build and before the owner accepts, or when asked whether the code does what the spec says."
---
# verify: does the code do what the spec says?

A named test does not prove the criterion. Read the code, run the test, then judge. The agent that built it never verifies it: use a fresh agent or another session.

**Without the kit:** any list of acceptance criteria works, from a file or the chat.

## Steps
1. **Read** the SPEC criteria (`specs/releases/SPEC-vX.Y.Z.md`) and the change.
2. **Locate** the code for each criterion: file and line. None found is a finding.
3. **Run** the test it names and note the result. A test that would pass without the code proves nothing: say so.
4. **Judge** each criterion:
   - **met:** the code does it and the test shows it.
   - **not met:** the code or the test contradicts it; say what is missing.
   - **cannot tell:** no test, not runnable here, or the criterion is vague.

## Output
One table `AC | Code | Test run | Verdict`, then at most three lines on what to fix first.

## Never
Edit code, tests or the spec. Treat the verdict as approval or as a gate: it is advice.

## See also
One job per skill: `spec` (writes the criteria), `build-spec` (the code), `close` (landing).
