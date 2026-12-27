---
type: Guide
title: Two minute demo
description: "Watch the build check block work with no recorded yes, then pass."
---
# Two minute demo

From a clone, with `bash` and `python3`:

```bash
bash scripts/demo/run.sh
```

It runs the real kit scripts on a made-up repo, in a new temporary folder:

| Step | What you see |
|---|---|
| 1 | A card sits in In Development, nobody said yes. The build check says **BLOCKED**. |
| 2 | The owner says yes in chat. The agent records the words on the issue. |
| 3 | The same check says **PASSED**. |

All data is demo data. A [fake `gh`](../../scripts/demo/fake_gh.py) stands in for GitHub, so it needs no account and writes nothing to the network.

It is not a lock. By default the agent asks and records your yes itself, and a `Skipped:` line passes the check, flagged. A [hard lock](../gate-modes.md) is optional.

[Back to the README](../../README.md)
