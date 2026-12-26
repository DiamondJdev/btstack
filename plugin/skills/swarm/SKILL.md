---
name: swarm
description: "Fan out N parallel workers, drain them, and return one report. Use for /bt-stack:swarm, 'swarm this', or parallel coverage, races, gauntlets, and exploration."
disable-model-invocation: true
---

# Swarm

If this chat has not loaded BT stack yet, read `~/.agents/skills/bt-stack/SKILL.md` first and do its step 1. Skip its table, because the user already picked this skill. Files such as `code.md` and `tools/` are in that folder.

## Start

Open a task list with one entry per phase before launching anything.

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape. Partition into slices, race N workers on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Pick the worker model from the `swarm workers` line in `~/.claude/rules/pstack-models.md`. Start a `codex:` entry as Model and effort in `code.md` says. With no line, with `auto` or `inherit-parent`, or with any other entry in Codex, leave `model` out so the workers run on this chat's model. If a model is refused, do the same and say so. For a model race, name each arm's model up front. Set each subagent's model and effort per Subagents in `code.md`.
4. Give each worker its own writable output when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Spawn all N workers in one message on the step 3 model. In Claude Code, that is one `Agent` call each, or one `delegate_task` call each for a `codex:` model. In Codex, one `spawn_agent` each, or what step 3 picks for a `codex:` model, then wait for all of them.

Give every worker that writes, builds or starts the app its own worktree, as Subagents in `code.md` says. They share one computer, so also give each its own port and data folder, and run only as many at once as it can take. Name the branch or commit each worker starts from.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it.

## Phase C: Aggregate

Read the terminal results. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used.
