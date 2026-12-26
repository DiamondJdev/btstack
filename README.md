# BT stack

One command for everything: `/bt-stack` in Claude Code, `$bt-stack` in Codex. It loads the reply style, then only what the task needs.

To pick a skill yourself, type its name: `/bt-stack:how` in Claude Code, `$bt-stack:how` in Codex. The names match [Lauren's pstack docs](https://github.com/cursor/plugins/tree/main/pstack), except that `/bt-stack` alone does the job of `poteto-mode`, and `setup-pstack` is `setup-bt-stack`.

## Where things are

| To change | Edit |
|---|---|
| What loads when, and when agents ask first | `SKILL.md` |
| How replies and prose sound | `plugin/skills/unslop/SKILL.md` |
| Research | `research.md` |
| Grilling and planning | `plan.md` |
| Coding rules and playbooks | `code.md` |
| What gets cut in review | `plugin/skills/deslop/SKILL.md` |
| Finishing work and PRs | `handoff.md` |
| Rules for subagents | `worker.md` and [Poteto agent](plugin/agents/poteto-agent.md) |
| Help, and prompts to copy | `plugin/skills/poteto-help/SKILL.md`, `help/` |
| One skill | `plugin/skills/<name>/SKILL.md` |
| One playbook | `plugin/skills/poteto-mode/playbooks/` |
| Which model does what | `plugin/skills/setup-bt-stack/SKILL.md` |

Run `python3 scripts/check.py` after an edit. To see whether an edit helps, run `python3 evals/run.py`: [how it works](evals/README.md).

`~/.agents/skills/bt-stack` links to this folder, so edits are live in the next chat.

## The guide

Ten pages on working this way: [start here](plugin/docs/guide/README.md). Lauren Tan wrote them for pstack in Cursor. They now describe BT stack in Claude Code and Codex.

## The `plugin/` folder

The plugin holds the skills, playbooks, principles, Poteto agent, and guide. Claude Code reads `.claude-plugin/plugin.json` in the plugin folder. Codex reads the portable `plugin.json` there and registers the bundled TOML agent through its own agents directory. See the [setup guide](plugin/docs/guide/01-setup.md#load-the-plugin-and-agent). To add a skill, copy the shape of an existing folder there, including `agents/openai.yaml`, which keeps its description out of every Codex chat.

The main `SKILL.md` stays outside. Inside a plugin, Codex would rename `$bt-stack` to `$bt-stack:bt-stack`.

The skills began as [pstack](https://github.com/cursor/plugins/tree/main/pstack) 0.15.51. This is a separate fork now and takes no updates from there.

What this stack changed or left out, and why: [docs/pstack-audit.md](docs/pstack-audit.md).

## Credits

Built from pstack (Lauren Tan), Cursor Team Kit (Eric Zakariasson), ponytail (Dietrich Gebert), i-have-adhd (Ayoub Ghriss), humanizer (Siqi Chen) and Superpowers (Jesse Vincent). All are MIT. Their notices are in `licenses/`.
