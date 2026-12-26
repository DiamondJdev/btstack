# Code

Say the goal and the smallest change that meets it. Then pick the playbook, put its steps in your task list, and follow them.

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

- A change to logic gets a failing test first. Watch it fail, make it pass. How: `pstack/skills/tdd/GUIDE.md`. Its "skip" cases apply only when no cheap test can exist. Then use the closest check that runs.
- Then use the real thing the way a user would. Web and Electron: `tools/control-ui.md`. Terminal: `tools/control-cli.md`. If the project has a `verify-*` skill, use it. If it has none and the app will be worked on again, offer `pstack/skills/create-verification-skill/GUIDE.md` once.
- "It compiles", "should work" and a subagent's word are not proof. Run it, read the output, show it.
- Two fixes built on the same idea have failed: test the idea itself before a third.
- A number you measured: `pstack/skills/benchmark-checklist/GUIDE.md`.

## Playbooks

In `pstack/skills/poteto-mode/playbooks/`. Skip a step that is bigger than the task, and say which.

| Work | File |
|---|---|
| Bug | `bug-fix.md` |
| New or changed behavior | `feature.md` |
| Same behavior, better shape | `refactoring.md` |
| Slow | `perf-issue.md`, or `hillclimb.md` to keep improving one number |
| Leak, spin, glitch, trace file | `runtime-forensics.md`, `trace-forensics.md` |
| Match a design exactly | `visual-parity.md` |
| Try an idea | `prototype.md` |
| Long or overnight run | `autonomous-run.md`, with `pstack/skills/show-me-your-work/GUIDE.md` |
| Take over or pause work | `session-pickup.md`, `pause-safely.md` |
| Watch a PR, land a stack | `babysit.md`, `shipping.md` |
| Many PRs at once | `autopilot-full.md`, `autopilot-stack.md` |
| Skill or prompt change | the `build-skill` skill, then `eval.md` |
| Clean up worktrees | `worktree-cleanup.md` |
| None fits | `pstack/skills/figure-it-out/GUIDE.md` |

Merging still needs a yes, including in `shipping.md` and `autopilot-full.md`. A request to land or merge named PRs is that yes.

Every playbook ends in `handoff.md`.

## Principles

When one applies, read `pstack/skills/principle-<name>/GUIDE.md`. Name it in the reply only if it changed a decision.

- **Shape**: foundational-thinking, redesign-from-first-principles, model-the-domain, type-system-discipline, boundary-discipline, minimize-reader-load
- **Change**: laziness-protocol, subtract-before-you-add, migrate-callers-then-delete-legacy-apis, outcome-oriented-execution, sequence-verifiable-units
- **State**: make-operations-idempotent, separate-before-serializing-shared-state
- **Truth**: prove-it-works, fix-root-causes, attack-the-premise, test-behavior-not-implementation, explain-the-number
- **Choice**: exhaust-the-design-space, experience-first, build-the-lever, encode-lessons-in-structure

## Subagents

You own the result. Do small work yourself. Send out work that is large, independent, or needs someone who did not write it, and check what comes back by running it.

- First line of every brief: `Read <this folder's absolute path>/worker.md before anything else.` Then the goal, the scope, and the check that proves it.
- Model and effort come from the role's line in `~/.claude/rules/pstack-models.md`. No line: the session's model.
- Give a retry to a fresh one, with the first brief and what went wrong.
- Fan-out: `pstack/skills/swarm/GUIDE.md`. Competing attempts: `pstack/skills/arena/GUIDE.md`. Trying to break a design or a risky diff: `pstack/skills/interrogate/GUIDE.md`.

## Names inside pstack guides

"The **name** skill" or `/name` means `pstack/skills/<name>/GUIDE.md`. `/deslop` and **no-comments** mean `review.md`. `control-ui` and `control-cli` are in `tools/`. Cursor tool names and features are in `apps.md`. Read it before your first subagent.

An older plan file may name `superpowers` or `ponytail` skills. They are gone. Follow the plan's tasks with this file.
