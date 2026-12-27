---
name: ai-manifest
type: Skill
description: Write an app's AI manifest (guardrails, policy, tools) and show it to the admin in plain words, so they see and tune what the AI does. Use when an app uses AI and nobody can see or change its rules.
---
# ai-manifest: rules people can read

One file, `ai-manifest.yml`, is the truth. The app's code enforces it; the admin reads and tunes it.

## Steps
1. **Find** what the AI does today: prompts, tools, limits, checks in code. Cite the file for each.
2. **Write** `ai-manifest.yml` in the three parts below.
3. **Show** it as three short plain tables (no code words) and ask what to change.
4. **Enforce** in code, never by prompt alone, with a test per guardrail. Look first at what exists (NeMo Guardrails, Guardrails AI, the agent framework's own hooks) and reuse it if it fits.
5. **Keep in step:** a test fails when a tool in code is missing from the manifest.

## Shape
```yaml
guardrails:   # fixed, the admin reads them
  - rule: Never give a medical diagnosis
    why: We are not a doctor
    example: "Asked about chest pain, it says to call one"
policy:       # tunable numbers
  - name: Messages per person per day
    value: 30
    recommended: 30
tools:        # what the AI may use
  - name: Send email
    does: Writes to the person who asked
    on: false
```

## Never
Put a secret or a personal detail in the manifest. Show a rule as enforced when nothing enforces it: mark it `enforced: false`.

## See also
One job per skill: `spec` (the change), `mock` (the admin screen).
