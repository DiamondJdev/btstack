# Code

Say the goal and the smallest change that meets it. Then pick the playbook, put its steps in your task list, and follow them.

## Where to work

Before the first edit, make a worktree and do all the work there, even for a one-line fix. The user's own folder stays as they left it, and no other agent can collide with you.

First run `plugin/playbooks/scripts/worktree-sweep.sh --delete <repo>`. It removes worktrees and local branches that earlier chats left after their PRs merged. Never delete one it kept. If it fails, carry on. Then:

`git worktree add ../<repo>-<short-name> -b <branch> <default branch, or the PR branch this builds on>`

Edit in place only when one of these is true:

- This folder is already a worktree or branch made for this task.
- The user said no commit or no PR, or asked for the change in this folder.
- The task needs their uncommitted changes.

A new worktree has no installed packages or `.env`. Install what the checks need. Say where the work is in the reply, and leave the worktree until the PR merges.

## Write less

Read the code the change touches first, end to end. Then stop at the first of these that works:

1. Does it need to exist? If not, skip it and say so.
2. It is already in this codebase. Reuse it.
3. The standard library or the platform does it.
4. An installed dependency does it. Never add one for a few lines.
5. The least new code that works.

- No abstraction, option or file for later. One caller means no layer.
- Delete before you add. Boring beats clever.
- Fix a bug where it starts. Check every caller of what you touch, and fix the shared function once.
- Between two small options, take the one that is right on edge cases.
- Mark a shortcut with a known limit: `ponytail: <limit>, <what to do when it bites>`.

Never cut these to save lines: checking input from outside, error handling that prevents data loss, security, accessibility, or anything the user asked for.

## Prove it

- A change to logic gets a failing test first. Watch it fail, make it pass. How: `plugin/skills/tdd/SKILL.md`. Its "skip" cases apply only when no cheap test can exist. Then use the closest check that runs.
- Then use the real thing the way a user would. Web and Electron: `tools/control-ui.md`. Terminal: `tools/control-cli.md`. If the project has a `verify-*` skill, use it. If it has none and the app will be worked on again, offer `plugin/skills/create-verification-skill/SKILL.md` once.
- "It compiles", "should work" and a subagent's word are not proof. Run it, read the output, show it.
- Two fixes built on the same idea have failed: test the idea itself before a third.
- A number you measured: `plugin/skills/benchmark-checklist/SKILL.md`.

## Playbooks

In `plugin/playbooks/`. Skip a step that is bigger than the task, and say which.

| Work | File |
|---|---|
| Bug | `bug-fix.md` |
| New or changed behavior | `feature.md` |
| Same behavior, better shape | `refactoring.md` |
| Slow | `perf-issue.md`, or `hillclimb.md` to keep improving one number |
| Leak, spin, glitch, trace file | `runtime-forensics.md`, `trace-forensics.md` |
| Match a design exactly | `visual-parity.md` |
| Try an idea | `prototype.md` |
| One task run to a finish line with nobody watching | `autonomous-run.md`, with `plugin/skills/show-me-your-work/SKILL.md` |
| Take over or pause work | `session-pickup.md`, `pause-safely.md` |
| Watch a PR, land a stack | `babysit.md`, `shipping.md` |
| Many PRs at once | `autopilot-full.md`, `autopilot-stack.md` |
| Skill or prompt change | `authoring-a-skill.md`, then `eval.md` |
| Clean up worktrees | `worktree-cleanup.md` |
| Large, cross-cutting, to be reviewed after stepping away, or none of these fits | `plugin/skills/figure-it-out/SKILL.md`. It picks the phases. A playbook above can still run one of them |

Merging still needs a yes, including in `shipping.md` and `autopilot-full.md`. A request to land or merge named PRs is that yes.

Every playbook ends in `handoff.md`.

## Principles

When one applies, read all of `plugin/skills/principle-<name>/SKILL.md`. Name it in the reply only if it changed a decision.

Shape:

- `laziness-protocol`: refactoring, sizing a diff, or tempted to add a layer. Prefer deletion and the smallest change.
- `foundational-thinking`: before writing logic. Settle core types, order of work, and what concurrent actors share.
- `redesign-from-first-principles`: a new requirement meets an existing design. Redesign as if it had always been there.
- `subtract-before-you-add`: ordering an addition or rewrite. Remove dead weight first.
- `minimize-reader-load`: code that is hard to trace. Count layers and hidden state, then collapse them.
- `model-the-domain`: stateful logic, many branches, or one assumption repeated across files. Put it in one structure.
- `boundary-discipline`: validation, error handling, framework adapters. Guard the edges, trust internal types.
- `type-system-discipline`: designing types or a signature. Make illegal states impossible.

Change:

- `outcome-oriented-execution`: a planned rewrite or migration. Head for the target, with no throwaway compatibility steps.
- `migrate-callers-then-delete-legacy-apis`: a new internal API while old callers exist. Migrate and delete in one go.
- `sequence-verifiable-units`: multi-step work, and stacking commits or PRs. Check each unit before the next.
- `make-operations-idempotent`: commands or loops that can crash and retry. Every run ends in the same state.
- `separate-before-serializing-shared-state`: two actors might write the same file, branch or key. Remove the sharing first.

Truth:

- `prove-it-works`: before saying done. Check the real thing, not a stand-in.
- `fix-root-causes`: debugging. Fix the first place it went wrong.
- `attack-the-premise`: two fixes built on one idea have failed. Test the idea.
- `test-behavior-not-implementation`: writing, changing or keeping a test. Assert what users of the code can see.
- `explain-the-number`: before you measure, and before you trust a measurement. Find what limits it.

Choice:

- `experience-first`: product or scope tradeoffs. Pick the user's result over easy code.
- `exhaust-the-design-space`: a new kind of interaction or design with no precedent. Build 2 or 3 and compare.
- `build-the-lever`: any non-trivial work. Write the script that does it or proves it.
- `encode-lessons-in-structure`: writing the same instruction a second time. Make it a lint, a check or a script.

Delegation:

- `guard-the-context-window`: large outputs, long files, repeated reads. Send bulk reading to subagents and keep summaries here.
- `never-block-on-the-human`: tempted to ask "should I?" about something that can be undone. Do it and show the result.

## Subagents

You own the result. Do small work yourself. Send out work that is large, independent, or needs someone who did not write it, and check what comes back by running it.

- First line of every brief: `Read <this folder's absolute path>/worker.md before anything else.` Then the goal, the scope, and the check that proves it.
- Put file paths and earlier results in the brief. The subagent has not seen this chat.
- Two that write at the same time each get their own worktree.
- Start a fresh agent for each task, follow-up, or retry. Include the original brief, later instructions, and the prior agent's result when they apply. Resume only when you need state that is costly to move, such as the agent's checkout, uncommitted edits, or a running process.
- Fan-out: `plugin/skills/swarm/SKILL.md`. Competing attempts: `plugin/skills/arena/SKILL.md`. Trying to break a design or a risky diff: `plugin/skills/interrogate/SKILL.md`.

### Playbook delegates

For direct playbook delegates, use `bt-stack:poteto-agent` as the Claude Code `Agent` subagent type and `poteto-agent` as the Codex `spawn_agent` agent type. Set `fork_turns: "none"` in Codex when available so the agent starts with the brief. Routed skills such as swarm and interrogate choose their own agents.

Give the delegate this BT stack checkout's absolute root in its brief. Give each code-writing delegate a worktree and name its base commit. When the host cannot select the custom agent, put the absolute path to `plugin/agents/poteto-agent.md` in the brief and tell the delegate to follow its body before starting. This also applies to T3 Code's `delegate_task`.

### How to start one

| | Claude Code | Codex |
|---|---|---|
| Other delegates | `Agent` with `subagent_type: "general-purpose"` | `spawn_agent`, then wait for it |
| Reading only | `Agent` with `subagent_type: "Explore"` | `spawn_agent` |
| Its own worktree | `Agent` with `isolation: "worktree"` | `git worktree add` first, then name the folder in the brief |

For reading only, also write "do not edit files" in the brief, and check `git status` after. For a worktree, name the commit it starts from. In T3 Code, its own instructions about `delegate_task` win over this table.

### Model and effort

Start from the role's line in `~/.claude/rules/pstack-models.md`. `opus high` means `model: "opus"` and `effort: "high"`. Codex delegates inherit the session's model settings by default. With no role line, the Claude Code Poteto agent defaults to Opus 5.5 at `xhigh` and other delegates inherit the parent's model. For an explicit `auto` or `inherit-parent` role on Claude Code, use an inherited-model agent and give it the path to the Poteto agent instructions as above. Do not retry a model that was refused. Keep the model, then set the effort the job needs:

- Hardest or subtlest work: one step up, never above `xhigh`.
- Judgment: one step down. Routine work: two steps down.
- Small mechanical edits, and checking someone's work: the `swarm workers` line.
- Panel seats keep the effort on their line.

A role or panel seat can name a Codex model as `codex:<model id> <effort>`, for example `codex:gpt-6.3-astra high`:

- Claude chat with `delegate_task`: call it with `target: {providerInstanceId: "codex", model: "<model id>", options: {reasoningEffort: "<effort>"}}`. Always pass the effort, after any step up or down above, because leaving it out can mean `low`. Add `isolation: "worktree"` when it writes. The brief still starts with the `worker.md` line, and a playbook delegate's brief also has the stack root and the `plugin/agents/poteto-agent.md` path.
- Claude chat without `delegate_task`: treat the entry as `inherit-parent` and say so in one line. In a panel, drop that seat, as arena does for a refused model.
- Codex chat: use `spawn_agent` with that model and effort when it offers them, else `delegate_task` as above, else the session's model.

A second opinion is the same prompt on another company's model. In T3 Code, use `delegate_task` with the first entry from the other company, skipping refused models, on the `arena cross-judge pool` line, at the effort on that line: a `codex:` entry from a Claude chat, or a Claude entry from a Codex chat. With no such entry, use the first model from that company that `orchestrator_capabilities` lists and that was not refused, at `high`, and say which. For a Claude entry, `model` is the first id `orchestrator_capabilities` lists for that name, and the effort goes in `options: {effort: "<effort>"}`. Where `delegate_task` is missing, use the other model on the panel line and say both came from one company.

`control-ui` and `control-cli` in a guide are the files in `tools/`. An older plan file may name `superpowers` or `ponytail` skills. They are gone. Follow the plan's tasks with this file.
