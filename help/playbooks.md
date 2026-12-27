# Playbooks

Every playbook. Open one to see what it does, when it runs, and a prompt that picks it. Playbooks have no name to type. Describe the task and `/bt-stack` picks one.

## authoring-a-skill

Writes or changes a skill, in the right folder for each app, and tests that it loads.

Use it when:

- A workflow should become a skill.
- An existing skill needs a change.

```text
/bt-stack write a skill for <workflow>
```

## autonomous-run

Drives one task to a check that can pass or fail, with nobody watching. It verifies each step and keeps a decision log.

Use it when:

- You're stepping away and the finish line is clear.

```text
/bt-stack im going to bed. <goal> in a fresh worktree off <base>. done means <checks>. keep a decision log. /loop until done.
```

## autopilot-full

Runs a queue of PRs from build to merge, with one owner for each and separate agents that check the code. It still asks before it merges.

Use it when:

- You have several independent changes to land.

```text
/bt-stack full autopilot on this queue. each item is independent.
```

## autopilot-stack

Runs a queue of PRs the same way as Autopilot-full, and stops when each one is verified and green. You do the merging.

Use it when:

- You want the PRs ready but want to land them yourself.

```text
/bt-stack autopilot these changes, but don't merge. i'll land them.
```

## babysit

Watches a PR and clears what blocks it, such as failing checks and review comments. It stops when the PR is ready to merge.

Use it when:

- A PR is open and needs to get to green.
- You want a one-time status check.

```text
/bt-stack babysit this pr. get it green.
```

```text
/bt-stack check on pr <number>. anything outstanding?
```

## bug-fix

Reproduces the bug first, finds the cause from evidence, makes the smallest fix, and runs the reproduction again.

Use it when:

- Something is broken.

```text
/bt-stack <symptom>. repro first, then fix and verify.
```

## eval

Tests a change to a skill or a prompt with blind comparisons, so you can tell whether it helped.

Use it when:

- You changed a skill and want to know if it's better.

```text
/bt-stack run the eval playbook on this skill change
```

## feature

Traces the code a feature touches, settles the design, builds it in small steps, and checks it on the real app.

Use it when:

- You want new or changed behavior.

```text
/bt-stack add <behavior>. <current output> stays byte-identical. verify both.
```

## hillclimb

Improves one number over many attempts. Each attempt makes one change, measures it, and keeps or reverts it.

Use it when:

- You have a metric and a target.
- A single fix won't be enough.

```text
/bt-stack get the cold start under 400 ms. one change at a time, measure each, revert what doesn't help.
```

## investigation

Answers a question about the code without changing it. The answer cites where each fact came from.

Use it when:

- You want to understand or decide before touching code.

```text
/bt-stack investigate why <symptom>. don't change any code yet.
```

## multi-phase-plan

Writes a plan for work that spans phases or several PRs, with a check at the end of each step. It doesn't start the work.

Use it when:

- The work is too big for one PR.
- The design is settled and you want the order.

```text
/bt-stack turn this design into a plan. small verifiable PRs, each with its own verification steps.
```

## pause-safely

Stops at a safe point and leaves notes a new agent can continue from.

Use it when:

- You need to stop a run partway through.

```text
/bt-stack pause safely
```

## perf-issue

Measures the slow operation, fixes the cause the trace shows, and measures again.

Use it when:

- Something is slow, such as a page load, a query or a command.

```text
/bt-stack the checkout page takes 6 seconds to load. trace it, fix the measured cause, show me before and after.
```

## prototype

Builds a few quick throwaway versions of an idea so you can compare them before the real build.

Use it when:

- You aren't sure which design is right.

```text
/bt-stack prototype a few options for <feature>. take screenshots or videos for me to compare.
```

## refactoring

Changes the structure of code and proves its behavior stayed the same.

Use it when:

- The code works but is hard to change.

```text
/bt-stack move <code> into one module, zero behavior change. record the current output first and prove it's unchanged after.
```

## runtime-forensics

Diagnoses a running process from real captures, such as a CPU profile or a heap snapshot. It returns a diagnosis and leaves the fix for later.

Use it when:

- The app has a memory leak, spins the CPU or glitches while it runs.

```text
/bt-stack the app uses 100% cpu after an hour. profile it and tell me why. no fix yet.
```

## session-pickup

Reads what an earlier chat or branch already did and continues from there without redoing it.

Use it when:

- You're taking over unfinished work.

```text
/bt-stack take over this branch. read the decision log, find what's done, and continue. don't redo finished work.
```

## shipping

Checks each PR in a stack on its own, then merges the ones that passed, in order.

Use it when:

- A stack of PRs is ready to merge.

```text
/bt-stack land the stack.
```

## trace-forensics

Finds the cause of a problem from a trace, a profile or a snapshot you already have.

Use it when:

- Someone sent you a capture file.

```text
/bt-stack read trace.json.gz and tell me what blocked the main thread
```

## visual-parity

Makes one interface match another exactly, and proves it with image comparisons.

Use it when:

- You're moving a component to a new library and it must look the same.
- You have a design mockup, such as a Figma export, and the screen must match it exactly.

```text
/bt-stack move the settings page to <library>. it must match the current one pixel for pixel.
```

```text
/bt-stack build the pricing page from <mockup file or link>. it must match the mockup pixel for pixel. show me the image diff.
```

## worktree-cleanup

Checks which worktrees are safe to delete, removes those, and asks about any that hold uncommitted work.

Use it when:

- Your disk is full, and copies of the repo from old tasks take up the space.

```text
/bt-stack what's eating my disk? prune the worktrees that are safe to prune.
```
