# Set up BT stack

In this page you link the folder, pick which models the stack uses, and run your first task.

## Link the folder

You need Git and Python 3. Clone the repo into a folder you will keep, because the apps read the stack from there:

```bash
git clone https://github.com/diamondjdev/btstack.git
cd btstack
python3 scripts/install.py
```

The last line it prints starts with "BT stack is linked". The installer links this folder into `~/.agents/skills` and `~/.claude/skills`, where Claude Code, Codex, OpenCode, and Freebuff look for skills. In Claude Code, it allows Read on the stack folder and its links in `~/.claude/settings.json`, so commands can open shared instructions in default permission mode. It preserves your other Claude settings.

OpenCode 1.x lists every skill it finds in each chat. If `~/.config/opencode` exists, the installer adds `permission.skill` rules to `opencode.json` that hide the inner skills from the model. `/how` and the others still run when you type them. Your own skills with the same names stay visible. To show an inner skill again, change its rule to `allow`. If you install OpenCode later, run the installer again.

If you have older generated commands such as `/how` and `/deslop`, the installer moves their folders and links into the backup path it prints. Use `/bt-stack:how` and `/bt-stack:deslop` in Claude Code, or `$bt-stack:how` and `$bt-stack:deslop` in Codex.

## Load the plugin and agent

Claude Code needs nothing more. Codex needs the commands below.

In Claude Code, the installer already linked the plugin. It adds skills such as `/bt-stack:how` and registers `bt-stack:poteto-agent` as a background delegate. Its default is Opus 5.5 at `xhigh`.

In Codex, run these from the BT stack checkout:

```bash
codex plugin marketplace add "$PWD"
codex plugin add bt-stack@bt-stack-local

codex_agents_dir="${CODEX_HOME:-$HOME/.codex}/agents"
mkdir -p "$codex_agents_dir"
cp "$PWD/plugin/agents/poteto-agent.toml" "$codex_agents_dir/poteto-agent.toml"
```

The marketplace installs the namespaced skills. Codex reads the copied agent file and gives it the session's model and effort settings. Start a new session after setup.

## Check that it worked

Start a new chat and ask for help:

```text
/bt-stack:poteto-help which skill should i use to fix a bug?
```

It should answer with a prompt you can send, without starting any work. If Claude Code doesn't know the command, run the installer again and read what it prints. If Codex doesn't know it, run the Codex commands above again.

## Pick your models

Run:

```text
/bt-stack:setup-bt-stack
```

[`/bt-stack:setup-bt-stack`](../../skills/setup-bt-stack/SKILL.md) detects the models you have access to, asks for a reasoning budget, shows you each role (code delegates, judgment, the review panels), and asks what you want. Answer the questions. It writes `~/.claude/rules/pstack-models.md`, a small rule the skills read. Each line is a role, a model, and an effort:

```text
bug-fix: sonnet high
judgment and prose: opus xhigh
interrogate reviewers: sonnet high, opus high
```

These lines fix bugs on a cheaper model and keep judgment on Opus. You can edit the file by hand. The next chat uses it.

The defaults are the same as the `large` budget. Code, prose, and judgment run on Opus at `xhigh` effort, and the review panels and swarm workers run at `high`. No role runs above `xhigh`. `medium` lowers each role one level and `small` lowers it two, and both spend fewer tokens.

Setup asks for a budget first, then shows the roles and asks if you want to change any. If you're new, keep `large`, or pick `medium` to spend less, and accept the roles as shown. You only override what you care about.

Most roles with no line in the rule run on the chat's model. There are two exceptions: `bt-stack:poteto-agent` runs on Opus 5.5 at `xhigh`, and the arena and interrogate panels run one Opus and one Sonnet agent at `high`. A rerun keeps every choice you made yourself. Claude Code uses these lines for its subagents. Codex runs its own subagents on the chat's model, and uses the lines only for work it sends to Claude and for `codex:` entries.

In T3 Code, a role can also run on a Codex model from a Claude chat. Setup lists the Codex models you have and writes your pick as `codex:<model id> <effort>`. It also offers one for each review panel and for the arena judge.

You might be wondering what `inherit-parent` and `auto` do. Set a role to either one and its subagents run on the chat's model. Both mean the same thing, and neither is a model name. For a panel role the value is a list, and one subagent runs per entry, so the list length sets the panel size. Setup also configures `swarm workers`, the default model for every `/bt-stack:swarm` worker unless a race names a model for each arm.

## Accept the verification offers, or don't

At the end of setup, `/bt-stack:setup-bt-stack` looks for a way to prove app behavior in your project, either a `verify-*` skill or an existing harness. If it finds neither, it offers once to generate one with [`/bt-stack:create-verification-skill`](../../skills/create-verification-skill/SKILL.md).

Say yes and it writes `.agents/skills/verify-<app>/`, linked into `.claude/skills/`, a project-local skill that teaches agents to drive your app the way a user does. It proves the skill works once before handing it over. Say no and setup moves on. You can run `/bt-stack:create-verification-skill` yourself any time. [Verify and ship](./06-verify-and-ship.md#create-a-project-verification-skill) covers it in depth.

If you're new to this, say yes. An agent that can check its own work keeps going until the check passes. An agent that can't hands every result back to you to check by hand. Of everything in this guide, the verification skill pays off the most.

Then setup offers once to generate a formal verification skill with [`/bt-stack:create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md), unless the project already has one. Tests check the cases someone thought to write. A formal verification skill checks one key property of your code, such as "a job never runs twice at once", in every case within a stated scope. Say yes when your code has concurrency, retries, a state machine, or a parser, where a bug is costly and tests rarely reach the case that breaks. Otherwise say no, and run it later if that changes. [Verify and ship](./06-verify-and-ship.md#prove-a-property-with-a-formal-verification-skill) covers it.

After setup, start a new chat. The model rule applies to new sessions.

## Keep the cost in check

BT stack spends extra tokens on subagents and review panels. That's the price of the rigor. To spend fewer:

- Rerun `/bt-stack:setup-bt-stack` and pick a smaller reasoning budget or cheaper models. A strong model in the main chat with cheaper, faster models in the code roles is a good split.
- Set a role to `auto` or `inherit-parent` so it runs on the chat's own model.
- Shorten a panel list. Each entry runs one subagent.
- Save `/bt-stack` for work that needs rigor. A small, obvious edit doesn't.

## Run your first task

Pick something real but small, and describe it the way you'd describe it to a colleague:

```text
/bt-stack add a --json flag to this command. text output stays byte-identical. verify both.
```

Watch the task list. Its first items are the matched playbook's steps copied in, the Feature playbook for this prompt.

From here you can type normal follow-ups. The stack is meant to stay on for the whole chat. If it fades after many turns, type `/bt-stack` again.

## Load the stack without typing it

This step is optional. If you often forget `/bt-stack`, add this rule to `~/.claude/CLAUDE.md` for Claude Code, `~/.codex/AGENTS.md` for Codex, or `~/.config/opencode/AGENTS.md` for OpenCode:

```markdown
## BT stack

If my first message does not start with `/bt-stack` or `$bt-stack`, load the `bt-stack` skill before anything else.
Skip it if you are a subagent, or if your instructions already set a persona or an exact output format.
```

## Update

Get the new version and run the installer again from the stack folder:

```bash
git pull
python3 scripts/install.py
```

Then start a new chat. In Codex, also run the commands in [Load the plugin and agent](#load-the-plugin-and-agent) again, because Codex keeps its own copy.

## Uninstall

There is no uninstall script. To unlink the stack, remove its three links. This leaves the folder you cloned alone:

```bash
rm ~/.claude/skills/bt-stack
rm ~/.claude/skills/bt-stack-commands
rm ~/.agents/skills/bt-stack
```

For Codex, remove the plugin and the agent file too:

```bash
codex plugin remove bt-stack@bt-stack-local
codex plugin marketplace remove bt-stack-local
rm "${CODEX_HOME:-$HOME/.codex}/agents/poteto-agent.toml"
```

Then clean up the settings, where they exist:

- `~/.claude/settings.json`: delete the `Read(...)` lines under `permissions.allow` that name the stack folder, `skills/bt-stack`, or `skills/bt-stack-commands`.
- `~/.config/opencode/opencode.json`: delete the `deny` rules under `permission.skill` for the stack's skills.
- `~/.claude/rules/pstack-models.md`: delete the file.
- `CLAUDE.md` or `AGENTS.md`: delete the "BT stack" rule if you added it.
- Your projects: delete any verification skill that setup wrote, such as `.agents/skills/verify-<app>/` and its link in `.claude/skills/`. Keep it if your team uses it.
- Your home folder: if the installer archived old commands, delete the `.bt-stack-legacy-` folder.

Now you can delete the folder you cloned.

Next: [Route work through `/bt-stack`](./02-poteto-mode.md).
