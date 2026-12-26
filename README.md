# BT stack

One command for everything: `/bt-stack` in Claude Code, `$bt-stack` in Codex. It loads the reply style, then only what the task needs.

To pick a skill yourself, type its name: `/how` in Claude Code, `$how` in Codex. The names match [Lauren's pstack docs](https://github.com/cursor/plugins/tree/main/pstack), so `/poteto-mode`, `/unslop` and `/no-comments` work too. Principles are the exception: use `/bt-stack principle-<name>`.

## Where things are

| To change | Edit |
|---|---|
| What loads when, and when agents ask first | `SKILL.md` |
| How replies and prose sound | `style.md` |
| Research | `research.md` |
| Grilling and planning | `plan.md` |
| Coding rules and playbooks | `code.md` |
| What gets cut in review | `review.md` |
| Finishing work and PRs | `handoff.md` |
| Rules for subagents | `worker.md` |
| Help, and prompts to copy | `poteto-help.md`, `help/` |
| One skill or playbook | `pstack/skills/` |
| Which model does what | `setup-bt-stack.md` |
| Which skills you can type by name | `scripts/link_commands.py`. Rerun it after you add, rename or delete a guide |

Run `python3 scripts/check.py` after an edit. To see whether an edit helps, run `python3 evals/run.py`: [how it works](evals/README.md).

`~/.agents/skills/bt-stack` links to this folder, so edits are live in the next chat.

## The guide

Ten pages on working this way: [start here](pstack/docs/guide/README.md). Lauren Tan wrote them for pstack in Cursor. They now describe BT stack in Claude Code and Codex.

## The `pstack/` folder

It holds the skills, playbooks, principles and guide that began as [pstack](https://github.com/cursor/plugins/tree/main/pstack) 0.15.51. This is a separate fork now. It takes no updates from there, so edit these files like any other.

What this stack changed or left out, and why: [docs/pstack-audit.md](docs/pstack-audit.md).

## Credits

Built from pstack (Lauren Tan), Cursor Team Kit (Eric Zakariasson), ponytail (Dietrich Gebert), i-have-adhd (Ayoub Ghriss), humanizer (Siqi Chen) and Superpowers (Jesse Vincent). All are MIT. Their notices are in `licenses/`.
