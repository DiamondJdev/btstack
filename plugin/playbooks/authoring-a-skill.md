### Authoring or modifying a skill

**You own the skill's voice.**

1. Use the user's `build-skill` skill if there is one, else the app's own skill creator, else write `SKILL.md` by hand. The real folder goes in `.agents/skills/`, which Codex reads, with a link from `.claude/skills/` for Claude Code.
2. Validate the skill: frontmatter has `name` and `description`, referenced files exist, cross-skill links resolve.
3. Test cases if structural. Skip if subjective.
4. Finish with `handoff.md`.

When in doubt, delete. Keep only prose that changes a decision. Tell it to do the thing and skip the reason. Explain only when the rule is confusing without one. Match tone to scope. Point at structural sources (types, READMEs, config) per the **encode-lessons-in-structure** principle skill. Delegate to other skills by path. Don't restate. A workflow you keep hitting but isn't captured → propose a new skill.

**Reply:** summary of the skill, key design decisions, validation notes.
