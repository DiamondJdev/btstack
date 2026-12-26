---
name: no-comments
description: "Strip comments and silenced lint rules that do not earn their place. Use for /bt-stack:no-comments."
disable-model-invocation: true
---

# No comments

If this chat has not loaded BT stack yet, read `~/.agents/skills/bt-stack/SKILL.md` first and do its step 1. Skip its table, because the user already picked this skill. Files such as `code.md` and `tools/` are in that folder.

**Scope**: what the user names, else the branch against its base, uncommitted changes included. For more than about 50 changed lines, give this file and the scope to one fresh subagent, which reports and edits nothing.

Find these two things only:

- `comment:` one that repeats the code, marks a section, or excuses a workaround. A workaround comment means fix the code. One that forbids a change to our own code ("do not remove") goes too: offer the cheapest type, test or lint that enforces it, and list the rule as open if nobody takes the offer.
- `silenced:` an `eslint-disable`, `@ts-ignore`, `@ts-expect-error` or similar. Look up the rule. If it catches real bugs, fix the code and drop the line. Keep it only when the rule is wrong here or about style.

Leave alone: license headers, public API docs, `ponytail:` notes, links to an issue or RFC that explain a limit code cannot show, and comments about outside behavior we cannot change.

One line each: `<file>:L<line>: <tag> <what goes>. <what replaces it>.`

Then make the cuts and rerun the affected tests. Asked only to review, or sent as the reviewer: report and stop.
