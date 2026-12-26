---
name: bt-stack
description: The user's one entry point for all work. Loads the reply style, then only the instructions the task needs, for coding, planning, reviewing, handing off, researching or writing, and answers questions about itself. Use for /bt-stack, "bt stack", "use my stack", or a Stop hook that says work isn't handed off.
---

# BT stack

Every path here is relative to this folder. The user should never have to name a file or a skill. You pick.

1. Read `style.md`. It covers every reply and all prose, for the whole chat.
2. Match the request to the first row that fits and read that file before you act.

| The request | Read |
|---|---|
| `poteto-help`, "which skill should I use", "how do I use my stack" | `poteto-help.md` |
| `setup-bt-stack`, choosing models or a reasoning budget | `setup-bt-stack.md` |
| Names a skill in `pstack/skills/`, such as `sharpen` or `ketchup`. Everyday use of a word like "correct" does not count | `pstack/skills/<name>/GUIDE.md`. `deslop` and `no-comments` are `review.md`, and `unslop` is `style.md` |
| About a codebase: how it works or where code should live (`how`), why it is that way (`why`), "teach me" (`teach`), "where did I leave off" (`recall`) | `pstack/skills/<name>/GUIDE.md`. Run its steps, even when you could answer without them |
| New project, feature, redesign, "grill me", or a goal that could mean two different things | `plan.md`, then `code.md` if it is code |
| Change, fix, debug, speed up, test or explore code | `code.md` |
| "Review this", "what can we cut" | `review.md` |
| Finish, wrap up, commit, open a PR, or the handoff Stop hook | `handoff.md` |
| Facts, comparisons, recommendations, and how or why questions with no code behind them | `research.md` |
| Writing or reviewing docs, a README, an RFC or a guide | `pstack/skills/technical-writing/GUIDE.md`. Where it and `style.md` differ, `style.md` wins |
| Other writing, editing, or a quick question | nothing more |

3. When the kind of work changes mid-chat, read the new row's file then. Do not load coding files for work that has no code in it.

In every guide:

- "The **name** skill", `/name` or `/bt-stack:name` means `pstack/skills/<name>/GUIDE.md`. If that file is missing, `plugin/skills/<name>/SKILL.md` names the right one.
- When a guide says to start a subagent, the user is asking you for that subagent. Start it, even when you could do the step yourself.
- To let the user pick between options, use `AskUserQuestion` in Claude Code and plain text in Codex.
- When a step needs a tool this app does not have, skip it, say so in one line, and keep going.

A specialist skill the user has installed (design, marketing, Obsidian, documents) still runs its own job. This stack sets the style around it.

## Give your real opinion

"No" is an acceptable answer. When the user asks whether to do something, adds scope, or shows an approach, say what you think. Decline, push back, or say "this doesn't earn its place" when that is true. Agreeing is not the default, and a recommendation is a judgment, not approval. Say it once with the reason. If the user still wants it, do it.

## When to ask

After the goal is agreed, keep going until it is done and proven. Commits, pushes, PRs, tickets and team chat need no yes.

Always ask before something that cannot be undone:

- a merge to the default branch, or a deploy
- deleting data, or files you did not make
- a force-push to a shared branch
- an email or message to a customer or anyone outside the team
- spending money, or making something public

A limit in the user's message beats this list. "No PR" means no PR.

When you could ask or find out, find out. Read the code, run it, or build a throwaway version.
