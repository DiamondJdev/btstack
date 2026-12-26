# What changed from pstack

Compared on 2026-12-26 against pstack 0.15.51, the Claude Code copy. Every file was compared, and the rules in each replaced file were read one by one.

Verdicts:

- **Lost**: cut while shortening. There was no key reason. Worth restoring.
- **Minor**: cut while shortening, and small or mostly covered elsewhere.
- **Replaced**: something here does the same job.
- **Not usable**: needs Cursor or a tool that is not here.
- **Your call**: follows something you asked for.
- **Back**: was missing, now restored.

## Skills and files

| Dropped or changed | Why | Verdict |
|---|---|---|
| `poteto-help` | Its commands no longer matched | Back, as `poteto-help.md` and `help/` |
| `setup-pstack` | Your models were already set | Back, as `setup-bt-stack.md` |
| Guide, 10 pages, an index and 6 pictures | Not needed to run the skills | Back, word for word, in `pstack/docs/guide/` |
| 13 skills with no route: `sharpen`, `reframe`, `reflect`, `automate-me`, `blast-radius`, `correct`, `statechart`, `create-formal-verification-skill`, `maintain-formal-verification-skill`, `technical-writing`, `no-prose`, `ketchup-video`, `principle-never-block-on-the-human` | The files were copied but nothing pointed to them. An oversight | Back. Naming one now loads it, and `poteto-help` lists them |
| `SKILL.md` renamed to `GUIDE.md` in text about new skills | A bug in the import script. `create-verification-skill` and `automate-me` would have written skills that no app loads | Back. Fixed, and `check.py` now catches it |
| `SKILL.md` renamed to `GUIDE.md` for the copied skills | Codex would list all of them as separate skills | Replaced |
| Typing `/pstack:how` and so on | You asked for one command | Your call. Type `/bt-stack how` |
| `make-bot-ui` | Uses Cursor's `update_state` and webhooks | Not usable |
| Benny, the Slack bug-report automation | Runs on Cursor Automations | Not usable |
| `poteto-agent` | A wrapper that tells a subagent to read poteto-mode | Replaced by `worker.md` |
| `comment-sicko` | One line in `review.md` does its job. In two runs each, both removed 6 of 6 bad comments and kept 3 of 3 good ones | Replaced, except the next row |
| Its rule on `eslint-disable`, `@ts-ignore` and similar: keep one only when the lint rule is faulty or about style, else fix the code | Not carried into `review.md` | Lost |
| Its rule to keep links to issues or RFCs that explain a limit | Not carried into `review.md` | Lost |
| Main README | Marketing and install steps. Its tables repeat the guide | Minor |
| `statechart` tests, 443 files, 4.1 MB | Only for developing that tool. Its `npm test` no longer runs, the tool itself is complete | Minor |
| Plugin manifests, logo | Not a plugin any more | Not usable |

## Main instructions (`poteto-mode`)

| Rule | What happened | Verdict |
|---|---|---|
| "No is an acceptable answer": give real judgment, decline or push back, no agreeing by default | Only a short version for research survived | Lost |
| When each of the 24 principles applies | `code.md` lists names only, so an agent must guess from the name | Lost |
| Guard the context window: send bulk reading to subagents, keep summaries in the chat | Not in the principles list | Lost |
| Docs, PRs and commits go through `technical-writing` | Nothing in the normal flow calls it. `style.md` covers sentences, not document structure | Lost |
| Name the data shape before writing code | Still in the feature playbook and one principle | Minor |
| Crossing a function boundary means `architect` first | Not in `code.md`, but the feature and bug-fix playbooks and `plan.md` still say it | Minor |
| Large, cross-cutting or unattended work goes to `figure-it-out` | Now used only when no playbook fits | Lost |
| "Going to bed" or "don't stop" means keep going | The stack already runs to the end. The phrase itself has no rule | Minor |
| "Never hand the human a check you could run" | "Run it, show it" covers most of this | Minor |
| Label each claim measured, inferred or guess | Kept for research. Elsewhere, "say what was tested and what you are guessing" | Minor |
| Name every principle that shaped a decision, and only ones you read | Now named only when it changed a decision | Your call, for shorter replies |
| Final report opens with the goal | Replies open with the answer | Your call |
| Use any MCP tool without asking | Implied by "keep going", not stated | Minor |
| Ask before force-push, deploy, deleting data, messaging customers | Kept. Added: merging, deleting files it did not make, spending money, going public | Your call |
| No planning skill, "the best spec is code" | `plan.md` opens with a grill, then runs without stopping | Your call |
| `/deslop` before commit, `no-comments` before review | One lean review, run before the code review | Replaced |

## Subagents and models

| Rule | What happened | Verdict |
|---|---|---|
| Raise a role one step for the hardest work, lower it for routine work | Cut. Playbooks such as `bug-fix.md` still point to this rule, and it is not there | Lost |
| Small mechanical edits use the cheaper `swarm workers` line | Cut, so they may run on the pricier line | Lost |
| Review the diff and write your own summary of a subagent's work | "Check what comes back by running it" | Minor |
| Give file paths in a brief, not pasted contents | Cut | Minor |
| Resume an old subagent only for state that is costly to move | Always starts a fresh one | Minor |
| A refused model is never tried again in that run | Cut | Minor |
| Fable only when named, or after two failed Opus runs | Fable needs usage credits on your account | Your call |
| Gemini reviewers | Claude Code cannot start one | Not usable. T3 Code's `delegate_task` could use another vendor |
| "A second opinion is the same prompt on another vendor's model" | Panels are Sonnet and Opus, both Claude | Lost. A real drop in variety, and Codex could fill the seat |
| With no model line, use Opus at `xhigh` | Uses the chat's model | Replaced |

## Rules for workers (`worker.md`)

| Rule | What happened | Verdict |
|---|---|---|
| With no bar given: no worse than before, and its own tests pass | Cut | Lost |
| Block only for a failing run or a bug a user would hit | Cut | Lost |
| How to title, write and open a PR | `worker.md` has no PR format, and `handoff.md` tells delegated agents to stop. An autopilot worker has no PR instructions | Lost. The biggest gap for overnight runs |
| A worker that starts agents passes on `worker.md` | Workers start no agents unless told to | Minor |

## PR steps

| Rule | What happened | Verdict |
|---|---|---|
| Work in a separate worktree | Uses a branch in your folder | Lost. Matters when two agents share a repo |
| Follow-up PRs stack by base branch | Only the autopilot and shipping playbooks mention stacks | Lost |
| Opening a PR does not start babysitting it | Cut | Minor |
| Title `type(scope): subject`, naming a real symbol | Your format is `type: description` | Your call |
| `Scope` heading in the PR body | Folded into What changed | Minor |
| One-minute body, tradeoffs, blast radius, ready not draft, logs in a comment | Kept | Replaced |
| Code review on every PR | Added. Bug fixes took 78 seconds against pstack's 44 (3 runs each) | Your call |

## Writing rules (`unslop`)

Most rules are in `style.md`. These are not:

| Rule | Verdict |
|---|---|
| No colon in mid-sentence as a connector | Minor |
| No parentheses used in place of a dash | Minor |
| No "from X to Y" unless it is a real scale | Minor |
| Cut adverbs or use a stronger verb. Give the number | Lost |
| Cut any sentence that could appear unchanged in another project's docs | Lost |
| No praise or agreement openers | Minor. "No preamble" mostly covers it |
| Spell out arrows and abbreviations | Lost. It helps plain English |
| Banned words: additionally, foster, underscore, vibrant | Minor |

## Cursor-to-Claude notes (`apps.md`)

| Note | Verdict |
|---|---|
| Read only this project's chat logs, not every project's | Minor. `recall`, `automate-me` and session pickup still say it |
| The newest `.jsonl` is the current chat, and its `subagents/` folder holds subagent logs | Minor |
| When a skipped step leaves something a later step needs, leave a named placeholder | Minor |
| Which branch a worker checks out (`cloud_base_branch`) | Minor |
| Use `rg` when there is no `Grep` or `Glob` | Minor |
| Upgrading old Cursor model rules in setup | Not usable. Your rule file never had those values |

## Kept unchanged

All 24 principles, 19 of 22 playbooks, and every other copied skill have their original steps. Only file links, the line that points to the Cursor notes, and the name of the plugin that holds `/deslop` differ. The other three playbooks: Opening a PR is `handoff.md`. Investigation and Authoring a skill are intact, but `research.md` and the `build-skill` skill are used first.
