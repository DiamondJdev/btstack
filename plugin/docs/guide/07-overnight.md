# Run work while you sleep

This is the payoff for everything before it. An agent you can trust to verify its own work is an agent you can leave alone with a hard task. What makes that safe isn't hope. It's a checkable finish condition, an isolated worktree, and a decision log you audit in the morning.

![She waves goodnight from the door while robots keep the factory running, one updating a DECISION LOG wall board under a BUILD LOOP ACTIVE sign.](./images/overnight.jpg)

## Earn the trust before the loop

A loop you don't trust just produces unchecked work faster, and the mess compounds with every iteration. Before you leave one running, check that it has earned it:

- You've done the task once by hand, or watched an agent do it, so you know what good looks like.
- The agent has the tools and signals you'd use yourself: the verification skill, the profiler, the logs.
- Every stage proves its work and can stop the line when the work misses the bar.
- You've read a few transcripts and turned the repeated failures into tools, skills, or checks.

Make the loop autonomous only after all four hold. Until then, run it while you watch.

## The overnight contract

A good handoff has the goal, the finish condition, permissions, and an escape hatch. It doesn't need to be long:

```text
/bt-stack im going to bed. migrate every caller to the new parser in a fresh worktree off <base>.
done means zero old callers, all parser fixtures pass, old api deleted.
keep a decision log. don't ask me before committing.
keep going until done. if you're truly stuck after a few hours, stop and write up why.
```

To start from a version with blanks to fill in, copy the first prompt under [Away and back](../../../help/recipes.md#away-and-back).

Walk through what each line buys you:

- "im going to bed" is a session override. The agent stops asking about work that can be undone and keeps going. It still leaves merges, deploys, and [the rest of this list](./02-poteto-mode.md#what-it-does-without-asking-and-what-it-asks-first) for you.
- "done means..." turns the goal into checks every iteration can run.
- "fresh worktree off `<base>`" keeps the run from colliding with anything else you have open.
- "don't ask me before committing" covers a project rule that would make the agent ask first. The stack itself commits without asking.
- "keep going until done" starts the [Autonomous run playbook](../../playbooks/autonomous-run.md), which re-checks the finish condition. In Claude Code it can use the built-in `/loop` to wake itself. Codex has no `/loop`, so the agent keeps its turn open, or T3 Code wakes it on a schedule.
- The escape hatch lets it stop at a genuine dead end and write up why, which beats eight hours of creative goal reinterpretation.

Because you'll review this work after stepping away, `/bt-stack` routes it through [`/bt-stack:figure-it-out`](../../skills/figure-it-out/SKILL.md), which designs the run's phases before any code and wires in the decision log.

## Before you close the laptop lid

The agents run on your computer, so the run stops when something stops them. Check these before you leave it alone:

- **Sleep.** Plug the computer in and keep it awake. When a laptop sleeps, the run stops until it wakes.
- **Permission prompts.** A prompt waits for you all night. Pick a permission mode in your app that allows the commands the run needs.
- **Usage limits.** A run that reaches your plan's usage limit stops there.

If the run stopped early, start a chat in the same project in the morning:

```text
/bt-stack take over last night's run. read the decision log, find what's done, and continue. don't redo finished work.
```

## Stop a run on purpose

To stop a run, tell the agent to pause, or that you're about to go offline or restart the app. The [Pause safely playbook](../../playbooks/pause-safely.md) finishes or backs out of the current step, commits a work-in-progress checkpoint, and writes a resume note. A fresh chat picks the work up from that note through the Session pickup playbook. Saying "keep going" never triggers a pause.

## What the loop does all night

```mermaid
flowchart TD
    A[Check the finish condition] --> B[Make the smallest justified change]
    B --> C[Verify against the real artifact]
    C --> D{Progress?}
    D -->|Yes| E[Commit]
    D -->|No| F[Discard]
    E --> G[Log one decision row]
    F --> G
    G --> A
```

One change, one check, one log row, every iteration. Changes that didn't help get discarded, not left to ride. A plateau means pivot, not stop, and the finish condition never quietly relaxes to declare victory.

## The morning audit

[`/bt-stack:show-me-your-work`](../../skills/show-me-your-work/SKILL.md) is what makes the run reviewable. Each row records the time, phase, decision, reason, an evidence pointer, and the result, in a TSV at `decisions.tsv` (or `.audit/<task-slug>.tsv` when several runs share a directory). It stays local by default. Commit it when the work is ambitious enough that a reviewer needs the trail to trust the result.

When you're back, ask for the run in review form:

```text
/bt-stack:show-me-your-work catch me up on what you did last night
```

Before the skill hands back its summary, it has a model from another company read the trail and the transcript, and the reply ends with an Attention section listing what deserves your scrutiny. Read that section first, then the log rows it points at. You're auditing decisions, not re-reading the whole night.

For a quick status instead of an audit, run [`/bt-stack:ketchup`](../../skills/ketchup/SKILL.md) in the chat that ran the work. It reads only, and tells you in plain words what changed since your last message, with the screenshots and small diagrams the work produced. Then it lists each call waiting on you, such as a merge, an approval, or a choice between options, with its pick, the evidence, and the risk, so you can decide from the reply alone.

## When the night holds a queue, not a task

The contract above drives one task to one finish condition. Some nights hold more, a queue of independent changes or a whole program. Two playbooks and one skill scale the same trust up.

[Autopilot-full](../../playbooks/autopilot-full.md) runs a queue of independent PRs to merged. Each PR gets one owner agent that carries it from build through merge, and no owner merges on its own verdict. A swarm of fresh verifiers checks the owner's code-ready head. A later rebase or minor fix gets one fresh verifier, and only new behavior or a large new diff calls the full swarm again. Only a clean verdict on the patch that merges authorizes the merge. The stack asks you before anything merges to the default branch, and lands the PRs you name in your answer:

```text
/bt-stack full autopilot on this queue. each item is independent. have them all verified and ready for my yes by morning.
```

[Autopilot-stack](../../playbooks/autopilot-stack.md) is Autopilot-full without the merge. You wake up to verified PRs, each with its verdict, and you review and land them yourself. A PR stacks only on a PR it builds on. Pick it over Autopilot-full when you want your own eyes on the work before anything merges:

```text
/bt-stack autopilot these five changes, but don't merge. i'll land them in the morning.
```

A whole program, such as a migration across many packages, has no playbook of its own. `/bt-stack` routes large or cross-cutting work to [`/bt-stack:figure-it-out`](../../skills/figure-it-out/SKILL.md), which designs one rigorous run for it:

```text
/bt-stack migrate every package to the new store. own it until each one is converted and merged. i'll check in twice a day.
```

The agent still asks for your yes before the merges, because the prompt names no PRs.

## Run many projects in parallel

One chat can act as the coordinator. It doesn't write code. It hands each piece of work to a subagent in its own worktree, and in T3 Code those can be Claude or Codex agents, side by side. Start your prompts to the coordinator with `/bt-stack`. Each agent it starts reads [`worker.md`](../../../worker.md) first, so workers hold to the kickoff's bar, decide reversible calls instead of asking you, and open PRs ready for review when the brief asks for one.

A few habits help:

- Give each body of work its own coordinator chat, such as a feature, a migration, a perf push, or a tech-debt cleanup. Several can run side by side.
- Name the earlier chats that matter. The coordinator can read them and pass the useful parts on.
- Give each PR a verification swarm before it merges, and let Autopilot-stack or Autopilot-full carry the queue.
- Ask the coordinator for a plan backed by data, and have it answer open questions with prototypes before it asks you.

One prompt can carry a whole program, from research through execution:

```text
/bt-stack refactor this repo so its architecture is more agent friendly. use correct and architect on past commits and review comments to find the mistakes agents make most here. use recall for context from past chats. answer open questions with prototypes instead of asking me. come back with a plan backed by real data. once i approve it, run it with autopilot-stack or autopilot-full, and ask me which.
```

## Let loops start themselves

Every loop above still waits for you to start it. A scheduled or event-driven automation removes that step. Software maintenance splits into stages that suit this well: triage a report, reproduce it, fix it, verify the fix. Two rules keep such a line trustworthy:

- Every stage can stop the line. Triage can decide the report is expected behavior, repro can fail to reproduce it, and the fixer can judge the change too risky. Each of those outcomes is useful, because it keeps bad work from reaching the next stage, where it costs more to undo.
- Every stage hands over evidence. Repro attaches screenshots and video of the broken state, and the fix attaches before-and-after proof. A human can then check that the agent fixed the right thing before reading a line of code.

To put one on a timer, ask for it in T3 Code ("run this every weekday at 8"), use `/schedule` in Claude Code for a run in the cloud, or make an automation in the Codex app. Write the finish condition into the prompt, and say what the run must not do:

```text
every weekday at 8, run /bt-stack triage the new bug reports from the last day. repro each one. done means every report has a repro or a note saying why it doesn't. don't fix, merge, or close anything.
```

A cloud run doesn't have BT stack unless you put the stack in the repository. For a scheduled run that uses it, schedule it on your own computer.

**Pitfall:** a duration is not a finish condition. "work on this for 4 hours" gives the agent nothing to check, and you'll wake up to four hours of motion instead of a result. Give the run a check that can pass or fail.

Next: [Steer with principle names](./08-principles.md).
