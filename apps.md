# Cursor names in pstack guides

| Guide says | Claude Code | Codex |
|---|---|---|
| `Task` | `Agent` | `spawn_agent`, then wait for it |
| `AskQuestion` | plain text, or `AskUserQuestion` | plain text |
| todolist | the task tool if there is one, else a list in your reply | the plan tool |
| `subagent_type: generalPurpose`, `poteto-agent`, `comment-sicko` | `general-purpose`, with the first line from `code.md` | the default agent, same first line |
| `readonly: true` | `Explore`, plus "do not edit files" in the brief. Check `git status` after. | say "do not edit files" and check after |
| `environment: "cloud"` | `isolation: "worktree"`, naming the commit | a worktree, or `delegate_task` with `isolation: "worktree"` in T3 Code |
| `run_in_background`, `resume`, `file_attachments` | leave out. Start a new one and put paths and earlier results in the brief. | same |
| a model slug such as `claude-opus-5-5-xhigh-fast` | the role's line in `~/.claude/rules/pstack-models.md`: `opus high` means `model: "opus"`, `effort: "high"` | leave out, use the session's model |
| `pstack-models.mdc` | `~/.claude/rules/pstack-models.md` | same file, only for roles sent to Claude |
| `.cursor/skills/` | `.claude/skills/` | `.agents/skills/` |
| `.cursor/rules/` | `CLAUDE.md`, or `AGENTS.md` | `AGENTS.md` |
| chat transcripts | `~/.claude/projects/<path with / and . as ->/*.jsonl` | `~/.codex/sessions/` |
| `create-skill` | the `build-skill` skill | same |

In T3 Code, its own instructions about `delegate_task` win over this table.

Cursor Automations, Bugbot, cloud-agent dashboards, `/automate` and Grok bots do not exist here. Skip that step, say so in one line, and keep going. Read-only GitHub comments from any bot are ordinary review comments.

Leave out any field a tool does not accept.
