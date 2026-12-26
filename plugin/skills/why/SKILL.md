---
name: why
description: "Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds. Returns a cited read on decisions and tradeoffs. Use how for runtime behavior."
disable-model-invocation: true
---

# Why

If this chat has not loaded BT stack yet, read `~/.agents/skills/bt-stack/SKILL.md` first and do its step 1. Skip its table, because the user already picked this skill. Files such as `code.md` and `tools/` are in that folder.

Answer from the record, not the code: read the commits and PR discussions that introduced the target and each later change, and other sources if the trail is thin. Cite what the authors wrote, mark your own inferences as inferences, and say what the record does not answer.
