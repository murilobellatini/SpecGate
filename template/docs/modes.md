---
type: Guide
title: Delivery modes
description: From copilot to autopilot, who decides, who builds and where it stops.
---
# Delivery modes

Pick how much you hand over. Say the mode's name to your AI tool.

| Mode | Who decides | Who builds | Where it stops |
|---|---|---|---|
| copilot | You, every step | Main session | Each step |
| [build-spec](../.claude/skills/build-spec/SKILL.md) | You, one spec | Main session or agent | Tag |
| [ship-small](../.claude/skills/ship-small/SKILL.md) | You, scope once | Main session | Production |
| [batch-build](../.claude/skills/batch-build/SKILL.md) | You, each spec | Agents | Release, publishing is yours |
| [autopilot](../.claude/skills/autopilot/SKILL.md) | Main session and a reviewer | Agents only | Test environment |

copilot needs no skill: it is the normal way of working.

The old names deliver, agile delivery and bundle release are now build-spec, ship-small and batch-build.
