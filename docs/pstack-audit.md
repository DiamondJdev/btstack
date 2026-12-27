# What changed from pstack

Compared on 2026-12-26 against pstack 0.15.51, the Claude Code copy. Every file was compared, and the rules in each replaced file were read one by one.

Verdicts:

- **Restored**: cut while shortening, for no key reason. All 18 were put back later the same day.
- **Minor**: cut while shortening, and small or mostly covered elsewhere.
- **Replaced**: something here does the same job.
- **Not usable**: needs Cursor or a tool that is not here.
- **Your call**: follows something you asked for.
- **Back**: was missing, now restored.

## The fork, later the same day

This stack no longer takes updates from pstack. Every Cursor name was then replaced with what Claude Code and Codex use. Nothing below was dropped without a reason:

| Removed or changed | Why | Where it went |
|---|---|---|
| `apps.md`, the table of Cursor names | No guide uses a Cursor name any more | "How to start one" in `code.md`, the notes in `SKILL.md`, and each guide |
| The import script | No more updates to import | Gone |
| `no-comments` guide | It started an agent, Comment Sicko, that is not here | `no-comments`, with its rule about "do not remove" comments |
| Seven one-line files that said "replaced, read X" | Links now go straight to X | Gone |
| Cursor cloud agents | Neither app has them in this form | An agent in its own worktree on this computer. They share its ports and memory, so `swarm` says to give each its own port and limit how many run at once |
| Cursor's own Git host commands | You use GitHub | `gh` everywhere |
| Bugbot rules | Bugbot is Cursor's review bot | The same rules, for any review bot. The PR watcher now asks GitHub whether the author is a bot, so it sees Claude and Codex reviews |
| Gemini seats | Claude Code and Codex cannot start one | The judge is a Codex model from a Claude chat, and the reverse, through T3 Code |
| Guide: Custom Modes, Cursor Projects, Benny, `/make-bot-ui` | Cursor features | Rewritten for this stack, or cut for Benny and `/make-bot-ui` |
| Clearing Cursor's own app storage in worktree cleanup | Cursor only | Gone. It now says never to clear chat logs |

One bug came up on the way. The worktree cleanup script looked for chats only in Cursor's folder, so it called worktrees that Claude or Codex was using safe to delete. It now searches both apps' chats, and marks nothing safe when it finds no chats at all.

## Skills and files

| Dropped or changed | Why | Verdict |
|---|---|---|
| `poteto-help` | Its commands no longer matched | Back, as `poteto-help.md` and `help/` |
| `setup-pstack` | Your models were already set | Back, as `setup-bt-stack.md` |
| Guide, 10 pages, an index and 6 pictures | Not needed to run the skills | Back, in `plugin/docs/guide/` |
| 13 skills with no route: `sharpen`, `reframe`, `reflect`, `automate-me`, `blast-radius`, `correct`, `statechart`, `create-formal-verification-skill`, `maintain-formal-verification-skill`, `technical-writing`, `no-prose`, `ketchup-video`, `principle-never-block-on-the-human` | The files were copied but nothing pointed to them. An oversight | Back. Naming one now loads it, and `poteto-help` lists them |
| `SKILL.md` renamed to `GUIDE.md` in text about new skills | A bug in the import script. `create-verification-skill` and `automate-me` would have written skills that no app loads | Back. Fixed, and `check.py` now catches it |
| `SKILL.md` renamed to `GUIDE.md` for the copied skills | Codex would add every description to every chat | Back, as `SKILL.md`. `agents/openai.yaml` keeps the descriptions out |
| Typing `/pstack:how` and so on | You asked for one command, then for both | Back, as `/bt-stack:how` |
| `make-bot-ui` | Uses Cursor's `update_state` and webhooks | Not usable |
| Benny, the Slack bug-report automation | Runs on Cursor Automations | Not usable |
| `poteto-agent` | A delegate that reads the full workflow before starting | Restored for Claude Code and Codex. Reads `worker.md`, the BT stack skill, and the Principles index in `code.md` |
| `comment-sicko` | One line in `deslop` does its job. In two runs each, both removed 6 of 6 bad comments and kept 3 of 3 good ones | Replaced |
| Its rule on `eslint-disable`, `@ts-ignore` and similar: keep one only when the lint rule is faulty or about style, else fix the code | Not carried into `deslop` | Restored |
| Its rule to keep links to issues or RFCs that explain a limit | Not carried into `deslop` | Restored |
| Main README | Marketing and install steps. Its tables repeat the guide | Minor |
| `statechart` tests, 443 files, 4.1 MB | Only for developing that tool. Its `npm test` no longer runs, the tool itself is complete | Minor |
| `statechart` skill | Nobody used it, and it was about 10,200 lines of scripts with no tests here | Removed on 2026-12-26 |
| Plugin manifests | Removed when the stack moved to a standalone skill | Restored for Claude Code and Codex |

## Main instructions (`poteto-mode`)

| Rule | What happened at first | Verdict |
|---|---|---|
| "No is an acceptable answer": give real judgment, decline or push back, no agreeing by default | Only a short version for research survived | Restored |
| When each of the 24 principles applies | `code.md` lists names only, so an agent must guess from the name | Restored |
| Guard the context window: send bulk reading to subagents, keep summaries in the chat | Not in the principles list | Restored |
| Docs, PRs and commits go through `technical-writing` | Nothing in the normal flow calls it. `unslop` covers sentences, not document structure | Restored |
| Name the data shape before writing code | Still in the feature playbook and one principle | Minor |
| Crossing a function boundary means `architect` first | Not in `code.md`, but the feature and bug-fix playbooks and `plan.md` still say it | Minor |
| Large, cross-cutting or unattended work goes to `figure-it-out` | Now used only when no playbook fits | Restored |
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

| Rule | What happened at first | Verdict |
|---|---|---|
| Raise a role one step for the hardest work, lower it for routine work | Cut. Playbooks such as `bug-fix.md` still point to this rule, and it is not there | Restored |
| Small mechanical edits use the cheaper `swarm workers` line | Cut, so they may run on the pricier line | Restored |
| Review the diff and write your own summary of a subagent's work | "Check what comes back by running it" | Minor |
| Give file paths in a brief, not pasted contents | Cut | Minor |
| Resume an old subagent only for state that is costly to move | Always starts a fresh one | Minor |
| A refused model is never tried again in that run | Cut | Minor |
| Fable only when named, or after two failed Opus runs | Fable needs usage credits on your account | Your call |
| Gemini reviewers | Claude Code cannot start one | Not usable. T3 Code's `delegate_task` could use another vendor |
| "A second opinion is the same prompt on another vendor's model" | Panels are Sonnet and Opus, both Claude | Restored |
| With no model line, use Opus at `xhigh` | Uses the chat's model | Replaced |

## Rules for workers (`worker.md`)

| Rule | What happened at first | Verdict |
|---|---|---|
| With no bar given: no worse than before, and its own tests pass | Cut | Restored |
| Block only for a failing run or a bug a user would hit | Cut | Restored |
| How to title, write and open a PR | `worker.md` has no PR format, and `handoff.md` tells delegated agents to stop. An autopilot worker has no PR instructions | Restored |
| A worker that starts agents passes on `worker.md` | Workers start no agents unless told to | Minor |

## PR steps

| Rule | What happened at first | Verdict |
|---|---|---|
| Work in a separate worktree | Uses a branch in your folder | Restored |
| Follow-up PRs stack by base branch | Only the autopilot and shipping playbooks mention stacks | Restored |
| Opening a PR does not start babysitting it | Cut | Minor |
| Title `type(scope): subject`, naming a real symbol | Your format is `type: description` | Your call |
| `Scope` heading in the PR body | Folded into What changed | Minor |
| One-minute body, tradeoffs, blast radius, ready not draft, logs in a comment | Kept | Replaced |
| Code review on every PR | Added. Bug fixes took 78 seconds against pstack's 44 (3 runs each) | Your call |

## Writing rules (`unslop`)

Most rules are in `unslop`. These are not:

| Rule | Verdict |
|---|---|
| No colon in mid-sentence as a connector | Minor |
| No parentheses used in place of a dash | Minor |
| No "from X to Y" unless it is a real scale | Minor |
| Cut adverbs or use a stronger verb. Give the number | Restored |
| Cut any sentence that could appear unchanged in another project's docs | Restored |
| No praise or agreement openers | Minor. "No preamble" mostly covers it |
| Spell out arrows and abbreviations | Restored |
| Banned words: additionally, foster, underscore, vibrant | Minor |

## pstack's Claude Code notes

| Note | Verdict |
|---|---|
| Read only this project's chat logs, not every project's | Minor. `recall`, `automate-me` and session pickup still say it |
| The newest `.jsonl` is the current chat, and its `subagents/` folder holds subagent logs | Minor |
| When a skipped step leaves something a later step needs, leave a named placeholder | Minor |
| Which branch a worker checks out (`cloud_base_branch`) | Minor |
| Use `rg` when there is no `Grep` or `Glob` | Minor |
| Upgrading old Cursor model rules in setup | Not usable. Your rule file never had those values |

## Kept unchanged

All 24 principles, 19 of 22 playbooks, and every other copied skill have their original steps. File links, tool names, model names and folders differ. The other three playbooks: Opening a PR is `handoff.md`. Investigation and Authoring a skill are intact, but `research.md` is used first, and so is the user's `build-skill` skill if there is one.
