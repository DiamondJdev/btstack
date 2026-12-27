# The BT stack guide

BT stack is an add-on for coding agents such as Claude Code and Codex. You type `/bt-stack` and what you want. The agent then follows a set of steps for that kind of work and shows you proof that it's done.

It works best when you stop micromanaging the agent. You describe what you want and how you'll know it's done. `/bt-stack` picks the playbook, runs the other skills as the steps need them, and shows you the evidence. This guide teaches that habit with realistic prompts.

In Codex, type `$bt-stack` wherever these pages say `/bt-stack`. `/bt-stack:how` becomes `$bt-stack:how`.

Here's what you'll learn:

1. [Set up BT stack](./01-setup.md). Link the folder and pick your models.
2. [Route work through `/bt-stack`](./02-poteto-mode.md). Give it a goal and watch it pick a playbook.
3. [Understand the code](./03-understand.md). A read-only investigation, then `/bt-stack:how`, `/bt-stack:why`, `/bt-stack:teach`, and `/bt-stack:recall` before you edit anything.
4. [Design the change](./04-design.md). `/bt-stack:architect`, `/bt-stack:arena`, `/bt-stack:swarm`, `/bt-stack:interrogate`, prototypes, and plans before code locks in a shape.
5. [Build and clean the change](./05-build-and-clean.md). The build playbooks, `/bt-stack:tdd`, `/bt-stack:unslop`, and `/bt-stack:no-comments`.
6. [Verify and ship](./06-verify-and-ship.md). Prove behavior on the real app, formally verify what tests rarely reach, vet numbers with `/bt-stack:benchmark-checklist`, then open a focused PR and drive it to merged.
7. [Run work while you sleep](./07-overnight.md). Trust before loops, an overnight contract, a decision log you can audit, and coordinators and schedules that scale past one agent.
8. [Steer with principle names](./08-principles.md). The 24 names that redirect an agent mid-task.
9. [Make it yours](./09-make-it-yours.md). Your own mode, `/bt-stack:correct` for repeated mistakes, and how to test a skill change.
10. [Recipes and pitfalls](./10-recipes-and-pitfalls.md). Prompts to copy and mistakes to skip.

## What a skill, a playbook and a worktree are

These words come up on every page:

- **Skill:** instructions the agent loads for one job. You run one by typing its name, such as `/bt-stack:how`.
- **Playbook:** the list of steps for one kind of work, such as fixing a bug. You describe the task and `/bt-stack` picks the playbook.
- **Principle:** a short rule the agent works by. Name one to steer it, such as "apply prove it works".
- **Subagent:** another agent that the main one starts for part of the work.
- **Worktree:** a separate copy of the project's files on its own Git branch. Each task gets one, so two agents can't overwrite each other.

## Where to start

Read the pages in order the first time. After that, each page stands alone.

When you're stuck, or can't tell which skill fits, type [`/bt-stack:poteto-help`](../../skills/poteto-help/SKILL.md) with your question:

```text
/bt-stack:poteto-help which skill should i use to review this branch?
```

It answers, hands you a prompt to send, and links the skill or guide page the answer came from. It doesn't start the work, because a run spends real tokens, so you send the prompt when you're ready.

## If you only remember one thing

Give the agent a goal and a way to check it, in your own words:

```text
/bt-stack the export writes duplicate rows when a retry lands mid-run. repro first, then fix and verify.
```

You don't need to name a playbook or list skills. "repro first" and a checkable outcome are all the routing signal `/bt-stack` needs. It matches the Bug fix playbook, copies the steps into a task list, and calls the right skills as each step fires.

Next: [Set up BT stack](./01-setup.md).
