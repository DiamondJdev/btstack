---
name: setup-bt-stack
description: "Choose the stack's models and reasoning budget. Use for /bt-stack:setup-bt-stack."
disable-model-invocation: true
---

# Setup bt-stack

Write `~/.claude/rules/pstack-models.md`, which sets the stack's model per role. Claude Code loads every `.md` file in that folder into each new session. The file keeps its pstack name because the guides look for it. Codex uses these lines only for work it sends to Claude and for `codex:` entries.

## Steps

### 1. Detect available models

The detected models are the `model` values that the `Agent` tool schema lists, each with an effort from its `effort` values. In Codex, use what `orchestrator_capabilities` lists for Claude. In either app, when that tool exists, also detect each Codex model it lists, with the efforts in its `reasoningEffort` values. Write one as `codex:<model id> <effort>`. Model and effort in `code.md` says how to start one. If you cannot detect any, ask the user which ones they have. Never write a real model you have not confirmed is available. The aliases `inherit-parent` and `auto` are always valid even though they are not detected models.

A listed model can still be refused. Fable, for one, needs usage credits on some accounts. Before you write a model that the current rule does not use, start one tiny subagent on it. If that fails, it is not available.

### 2. Load current state

The default role-to-model mapping is the rule shape shown in step 5 below. If `~/.claude/rules/pstack-models.md` already exists, read it and treat its `# budget` line and its role values as the current choices. Otherwise start from those defaults. A line whose role is not in step 5, such as `hardest tasks`, `architect runners`, `reflect tooling`, or `why investigators`, is from a retired role. Drop it.

A `# budget: unlimited` line becomes `large`, because no role runs above `xhigh`. Every other value is the user's choice and stays, including every `inherit-parent` or `auto` value. Tell the user which values you replaced.

### 3. Budget, map, and confirm

**(a) Ask for a budget.** Prefer `AskUserQuestion` over free text. Offer these three options with these exact labels, and name the current budget when the rule records one. With no rule, say that `large` matches the defaults.

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Apply it.** Build the working table from the defaults, and on a re-run keep any role the user changed by model, list, or alias (`inherit-parent`, `auto`). Each role has a target effort, which is its default's effort moved by the budget. `large` keeps it, `medium` lowers it one step, and `small` lowers it two steps, on the ladder `xhigh` > `high` > `medium` > `low`. No role runs above `xhigh`, and a target at the bottom of the ladder stays there. Most defaults are at `xhigh`, and each budget label names where those land. Set the effort of every real model in the role, panel and `codex:` entries included, to the role's target. If a model does not offer that effort, use its highest one at or below the target, else mark the role as needing a choice. `inherit-parent` and `auto` do not change. So `medium` turns `opus xhigh` into `opus high` and `opus high` into `opus medium`, and `small` turns them into `opus medium` and `opus low`.

**(c) Show the roles and confirm.** Show every role with its model, marking any real model not in the detected set as needing a choice. Also list each line step 2 dropped. Ask whether to accept as-is or change specific roles, offering the detected models at `xhigh` or below plus `inherit-parent` and `auto` (both mean: this role runs on the parent chat model) as the options. Prefer `AskUserQuestion` over free text. For panel roles (arena runners, interrogate reviewers) the value is a list, and one subagent runs per entry, alias entries included, so the list length sets the count. `arena cross-judge pool` is also a list, but Arena runs one judge. The judge has to come from another company than the chat's model, so Claude entries judge only Codex chats and `codex:` entries judge only Claude chats, first entry first. With no `codex:` entry, a Claude chat asks a Codex model that T3 Code lists. It skips the judge where T3 Code is missing. When step 1 detected Codex models, offer to add a `codex:` entry to each panel and to the judge pool. An `inherit-parent` or `auto` value never judges. `swarm workers` is the default model for every worker unless a race or comparison assigns another model per arm.

### 4. Validate

Every real model written must be in the detected set and at `xhigh` or below. `inherit-parent` and `auto` always pass. If a chosen real model is not available, stop and ask again.

### 5. Write the rule

Write `~/.claude/rules/pstack-models.md` with no frontmatter, then the comment lines, the `# defaults: 3` line, a `# budget` line with the chosen label and the effort that label names, and one line per role, using the same labels the playbooks use. Overwrite the whole file so re-runs stay idempotent. Never put the role lines in `CLAUDE.md` or `AGENTS.md`. Shape:

```
# pstack model configuration. One line per role. Delete a line to fall back to the session's model.
# `inherit-parent` or `auto` as a value: the role runs on the parent chat model (omit Agent `model` and spawn `general-purpose`). Alias entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: large (xhigh)
feature, refactoring: opus xhigh
bug-fix: opus xhigh
perf-issue: opus xhigh
hillclimb: opus xhigh
judgment and prose: opus xhigh
arena runners: sonnet high, opus high
arena cross-judge pool: opus high, sonnet high
swarm workers: opus high
interrogate reviewers: sonnet high, opus high
```

Add `fable high` as a third panel seat when step 1 shows it works.

### 6. Confirm

Tell the user the rule was written and that it applies to new sessions. Re-running this updates it.

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with `/bt-stack:create-verification-skill`." On yes, follow `plugin/skills/create-verification-skill/SKILL.md`. On no, move on without pushing.

### 8. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code). If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with `/bt-stack:create-formal-verification-skill`." On yes, follow `plugin/skills/create-formal-verification-skill/SKILL.md`. On no, move on without pushing.

If this chat has not loaded BT stack yet, read `~/.agents/skills/bt-stack/SKILL.md` first and do its step 1. Skip its table, because the user already picked this skill. Files such as `code.md` and `tools/` are in that folder.
