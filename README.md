# BT stack

One command for coding, planning, review, research and writing: `/bt-stack`. It loads a plain-English reply style, then only the instructions the task needs.

## Install

You need Git and Python 3. Clone into a folder you will keep, because the apps read the stack from there:

```bash
git clone https://github.com/diamondjdev/btstack.git
cd btstack
python3 scripts/install.py
```

Start a new chat and type the command for your app:

| App | Command | One skill, such as `how` |
|---|---|---|
| Claude Code | `/bt-stack` | `/bt-stack:how` |
| Codex | `$bt-stack` | `$bt-stack:how`, after [the Codex setup](plugin/docs/guide/01-setup.md#load-the-plugin-and-agent) |
| OpenCode | `/bt-stack` | `/how` |
| Freebuff CLI | `/skill:bt-stack` | `/skill:bt-stack how` |

The stack is written for Claude Code and Codex. In OpenCode and Freebuff, it skips the steps that need a tool the app does not have.

To update, run `git pull` and the installer again. In Codex, also rerun the Codex setup, because Codex keeps its own copy of the plugin and agent. To pick a model for each role, run `/bt-stack:setup-bt-stack` in Claude Code.

You can also run `npx skills add diamondjdev/btstack`. It copies the main skill, without the `/bt-stack:how` commands in Claude Code. In OpenCode it does not hide the inner skills, which adds about 7,000 tokens to every chat.

## Skill names

The names match [Lauren's pstack docs](https://github.com/cursor/plugins/tree/main/pstack), except that `/bt-stack` alone does the job of `poteto-mode`, and `setup-pstack` is `setup-bt-stack`.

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
| One playbook | `plugin/playbooks/` |
| Which model does what | `plugin/skills/setup-bt-stack/SKILL.md` |

Run `python3 scripts/check.py` after an edit. To see whether an edit helps, run `python3 evals/run.py`: [how it works](evals/README.md).

The installer links the apps to this folder, so edits are live in the next chat.

## The guide

Ten pages on working this way: [start here](plugin/docs/guide/README.md). Lauren Tan wrote them for pstack in Cursor. They now describe BT stack in Claude Code and Codex.

## The `plugin/` folder

The plugin holds the skills, playbooks, principles, Poteto agent, and guide. Claude Code reads `.claude-plugin/plugin.json` in the plugin folder. Codex reads the portable `plugin.json` there and registers the bundled TOML agent through its own agents directory. See the [setup guide](plugin/docs/guide/01-setup.md#load-the-plugin-and-agent). To add a skill, copy the shape of an existing folder there, including `agents/openai.yaml`, which keeps its description out of every Codex chat.

The main `SKILL.md` stays outside. Inside a plugin, Codex would rename `$bt-stack` to `$bt-stack:bt-stack`.

The skills began as [pstack](https://github.com/cursor/plugins/tree/main/pstack) 0.15.51. This is a separate fork now and takes no updates from there.

What this stack changed or left out, and why: [docs/pstack-audit.md](docs/pstack-audit.md).

## Credits

Built from pstack (Lauren Tan), Cursor Team Kit (Eric Zakariasson), ponytail (Dietrich Gebert), i-have-adhd (Ayoub Ghriss), humanizer (Siqi Chen) and Superpowers (Jesse Vincent). All are MIT, and so is this stack: see [LICENSE](LICENSE). Their notices are in `licenses/`.
