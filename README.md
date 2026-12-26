# BT stack

One command for everything: `/bt-stack` in Claude Code, `$bt-stack` in Codex. It loads the reply style, then only what the task needs.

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
| Which model does what | `setup-bt-stack.md` |

Run `python3 scripts/check.py` after an edit.

`~/.agents/skills/bt-stack` links to this folder, so edits are live in the next chat.

## Lauren's guide

Ten pages on working this way, in her words: [start here](pstack/docs/guide/README.md). She wrote them for Cursor, so read `/poteto-mode` as `/bt-stack`, and `/how` as `/bt-stack how`.

## Lauren's updates

`pstack/` is a generated copy of [pstack](https://github.com/cursor/plugins/tree/main/pstack), taken from version 0.15.51. Don't edit it. Change the files above instead. To take an update:

```bash
git clone --depth 1 https://github.com/cursor/plugins /tmp/cursor-plugins
python3 scripts/import_pstack.py /tmp/cursor-plugins/harness/pstack/claude-code
python3 scripts/check.py && git diff --stat
```

What this stack changed or left out, and why: [docs/pstack-audit.md](docs/pstack-audit.md).

## Credits

Built from pstack (Lauren Tan), Cursor Team Kit (Eric Zakariasson), ponytail (Dietrich Gebert), i-have-adhd (Ayoub Ghriss), humanizer (Siqi Chen) and Superpowers (Jesse Vincent). All are MIT. Their notices are in `licenses/`.
