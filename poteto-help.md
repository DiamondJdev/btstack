# Poteto help

Answer the user's question about BT stack, which has pstack inside it, hand them a prompt they can send, and link the file the answer came from. For a help question, don't start the work. The user asked how, and a run spends real tokens, so let them send the prompt.

A message that asks for work, such as "use my stack to fix this bug", is not a help question. Go back to [`SKILL.md`](SKILL.md) and do the work.

This file maps questions to the skills and guide pages that hold the answers. Those files own the details. Read the file you route to before you quote it, and trust it when it disagrees with this map. Give the user the file's absolute path on this computer.

The guide pages are Lauren's own words, so they use Cursor's names. Translate before you answer: `/poteto-mode` is `/bt-stack`, any other `/name` is `/bt-stack name`, and `/setup-pstack` is `/bt-stack setup-bt-stack`. In Codex, `/bt-stack` is `$bt-stack`. [`apps.md`](apps.md) covers the rest.

## Find out what they need

Infer the need from the message and the conversation. A named situation, such as "which skill reviews a PR?", goes straight to its section. If the need is still unclear, ask one multiple-choice question with these options, then answer only the section they pick:

- Get set up
- Start a task
- Pick a skill for a situation
- Fix a run that went wrong
- Change the stack

Check the state that changes the answer, and mention it only when it does:

- No `~/.claude/rules/pstack-models.md` means setup hasn't run, so every role uses the session's model.
- No `verify-*` skill or other app harness in the project means agents have no scripted way to drive the app. Mention `/bt-stack create-verification-skill` when the question is about proving a change works.
- No formal verification skill in the project means no property is checked past what tests reach. Mention `/bt-stack create-formal-verification-skill` when the question is about a race, an invariant, or another case tests rarely hit. When one exists and the code it covers changed after the commit it records as last in sync, mention `/bt-stack maintain-formal-verification-skill` if the question touches that code.

When the model rule is missing and it matters, ask whether the user wants to pick a model for each role and a reasoning budget now. It matters when the user is new, the question is about setup or cost, or the answer depends on which models run. Ask at most once per chat. If the need is also unclear, ask both questions together. Offer two choices:

- Now: give them `/bt-stack setup-bt-stack` to type, and answer their question too.
- Later: answer their question, and add one line saying every role uses the session's model until they run `/bt-stack setup-bt-stack`.

## Get set up

BT stack is one folder, linked into `~/.agents/skills` for Codex and `~/.claude/skills` for Claude Code. Edits to it are live in the next chat. [`README.md`](README.md) says which file to edit for what.

1. Run [`/bt-stack setup-bt-stack`](setup-bt-stack.md) once to choose models. It asks for a reasoning budget, maps a model to each role, and writes a rule. The rule applies to new chats. Then it offers once each to generate a verification skill and a formal verification skill for the project, unless the project already has one.
2. Start a real task with `/bt-stack`, a goal, and a check that can pass or fail.

If the user forgets the command, the rule in `~/.claude/rules/common/bt-stack.md` (Claude Code) or `~/.codex/AGENTS.md` (Codex) loads the stack anyway. Offer to word their first prompt with them, per [`help/prompting.md`](help/prompting.md).

If cost is the worry, say where the tokens go and how to spend fewer. The stack spends extra tokens on subagents, review panels, and the code review it runs on every finished change. Rerun `/bt-stack setup-bt-stack` and pick a smaller budget or cheaper models. A role set to `auto` or `inherit-parent` runs on the chat's model, which saves tokens when the chat runs on a cheaper one. A shorter panel list runs fewer subagents, one for each entry.

## Start a task

`/bt-stack` matches the request to a row in [`SKILL.md`](SKILL.md). Coding work then goes to a playbook in [`code.md`](code.md), whose steps are copied into the task list and run the other skills as they need them. A good prompt states the goal and how to tell it's done. It doesn't list skills, because a hand-written sequence tends to drop or reorder steps the playbook would keep. Read [`help/prompting.md`](help/prompting.md) before you help word one. [Guide page 2](pstack/docs/guide/02-poteto-mode.md) has examples.

The stack is meant to stay on for the whole chat. Mid-chat, "new task" makes it match again from the top.

## Pick a skill

The default answer is `/bt-stack` with no skill name. It runs most of the others when its steps need them. Name a skill directly when the user wants more or less of something than the playbook gives. The user types `/bt-stack <name>`, such as `/bt-stack how do refunds work`. Read the skill before you recommend it, and give one example prompt.

| The user wants to | Skill |
|---|---|
| Do any task | `/bt-stack` alone |
| Settle the goal and the design by answering questions, before any work starts | [`grill me`](plan.md) |
| Find what a diff can lose | [`lean review`](review.md) |
| Check that the agent understood their goal and the problem before it starts | [`in-your-own-words`](pstack/skills/in-your-own-words/GUIDE.md) |
| Get a prompt rewritten deeper, not bigger, before sending it: what a top professional would add, their raw material and methods, and an outside check. It returns the prompt and doesn't do the task | [`sharpen`](pstack/skills/sharpen/GUIDE.md) |
| Learn the expert words for what they're building, including words borrowed from neighboring fields, with every cited source checked, and get their description rewritten with them | [`reframe`](pstack/skills/reframe/GUIDE.md) |
| Know how code works now, or where new code should live | [`how`](pstack/skills/how/GUIDE.md) |
| Know why code is shaped this way, or where a number came from | [`why`](pstack/skills/why/GUIDE.md) |
| Understand a change or subsystem, explained plainly | [`teach`](pstack/skills/teach/GUIDE.md) |
| Catch up on their own recent work on a topic | [`recall`](pstack/skills/recall/GUIDE.md) |
| Catch up on what changed in this chat since their last message, in plain words and small visuals, with every item waiting on them listed and decidable from the reply alone | [`ketchup`](pstack/skills/ketchup/GUIDE.md) |
| Catch up like `/bt-stack ketchup`, in a short subtitled video of slides, with the waiting calls as text under it | [`ketchup-video`](pstack/skills/ketchup-video/GUIDE.md) |
| Know what a small diff could break outside itself | [`blast-radius`](pstack/skills/blast-radius/GUIDE.md) |
| Settle types and module shape before code that crosses a function boundary | [`architect`](pstack/skills/architect/GUIDE.md) |
| Get several attempts at one brief, merged into the best one | [`arena`](pstack/skills/arena/GUIDE.md) |
| Run parallel checks over slices, or race workers | [`swarm`](pstack/skills/swarm/GUIDE.md) |
| Have different models review a diff and try to break it | [`interrogate`](pstack/skills/interrogate/GUIDE.md) |
| Fix a bug test-first when a cheap local test exists | [`tdd`](pstack/skills/tdd/GUIDE.md) |
| Apply TypeScript rules to `.ts` or `.tsx` work | [`typescript-best-practices`](pstack/skills/typescript-best-practices/GUIDE.md) |
| Strip comments before review, with a fresh reviewer when the diff is over about 50 lines | [`no-comments`](review.md) |
| Clean AI tells out of prose | [`unslop`](style.md). It is always on |
| Write docs, an RFC, a README, a PR description, or a commit message to a standard | [`technical-writing`](pstack/skills/technical-writing/GUIDE.md) |
| Hear the last reply again in plain words | [`bro`](pstack/skills/bro/GUIDE.md) |
| Give agents a scripted way to drive the app and prove behavior | [`create-verification-skill`](pstack/skills/create-verification-skill/GUIDE.md) |
| Bring a verification skill and its feature map back in line with the app | [`maintain-verification-skill`](pstack/skills/maintain-verification-skill/GUIDE.md) |
| Formally verify a race, invariant, or other property that tests rarely reach | [`create-formal-verification-skill`](pstack/skills/create-formal-verification-skill/GUIDE.md) |
| Bring a formal verification back in line after the code it covers changed, and learn whether a failure is drift or a bug | [`maintain-formal-verification-skill`](pstack/skills/maintain-formal-verification-skill/GUIDE.md) |
| Show a TLA+ model or a Lean 4 proof as Mermaid charts, with the shortest path to each rule break or unproven gap | [`statechart`](pstack/skills/statechart/GUIDE.md) |
| Vet a performance number before reporting or acting on it | [`benchmark-checklist`](pstack/skills/benchmark-checklist/GUIDE.md) |
| Run a large or cross-cutting change, or one to review after stepping away | [`figure-it-out`](pstack/skills/figure-it-out/GUIDE.md) |
| Keep a decision log during a run, and review it afterward | [`show-me-your-work`](pstack/skills/show-me-your-work/GUIDE.md) |
| Pick a model for each role and a reasoning budget | [`setup-bt-stack`](setup-bt-stack.md) |
| Turn their own working habits into a personal mode skill | [`automate-me`](pstack/skills/automate-me/GUIDE.md) |
| Turn what a finished task taught into skill edits | [`reflect`](pstack/skills/reflect/GUIDE.md) |
| Stop agents from repeating the same mistakes in this repo | [`correct`](pstack/skills/correct/GUIDE.md) |
| Audit agent-facing prose, replace enforceable rules with code and checks, and prune the rest by blinded ablation | [`no-prose`](pstack/skills/no-prose/GUIDE.md) |
| Find their way around the stack | `poteto-help` |

If a directory in `pstack/skills/` is missing from the table, read its frontmatter and route by its description. The `principle-*` directories are covered under principles below.

Close calls:

- `/bt-stack how` explains what the code does. `/bt-stack why` explains the reasons. `/bt-stack teach` runs one or both and explains the result plainly.
- `/bt-stack arena` gives every worker the same brief and merges the best parts. `/bt-stack swarm` splits work into slices or a race and returns one report.
- `/bt-stack interrogate` reviews the diff. `/bt-stack blast-radius` looks for breakage outside the diff and proves the one fact that makes the change safe.
- `/bt-stack recall` rebuilds context across recent chats. `/bt-stack ketchup` covers only this chat since the user's last message. Resuming one specific chat or branch is the Session pickup playbook.
- `/bt-stack figure-it-out` designs one rigorous run. The Autonomous run playbook drives one task to a finish condition.
- `/bt-stack correct` starts from recurring agent mistakes and encodes fixes. `/bt-stack no-prose` audits existing docs, rules, and skills top-down and deletes prose that fails blinded ablation.

What works differently here:

- `/bt-stack deslop` and `/bt-stack no-comments` are both `review.md`. `control-cli` and `control-ui` are in `tools/`.
- `/create-skill` is the `build-skill` skill.
- `/loop` is built into Claude Code. Codex has none.
- `make-bot-ui` is not here. It needs a Cursor Grok bot.

## Playbooks and principles

Playbooks are step lists, not skills, so they have no name to type. Describing the task picks one, and these phrases name one directly:

- "babysit this pr" or "check on pr 123" runs Babysit. It drives the PR to merge-ready and stops there.
- "land the stack" runs Shipping. Naming what to land is the yes it needs to merge.
- "take over this branch" runs Session pickup.
- "pause safely" runs Pause safely.
- "full autopilot on this queue" runs Autopilot-full, which still asks before it merges. "autopilot, don't merge" runs Autopilot-stack.
- "run the eval playbook" runs Eval.

The Playbooks section of [`code.md`](code.md) lists them. [`handoff.md`](handoff.md) replaces Opening a PR. [Guide page 6](pstack/docs/guide/06-verify-and-ship.md) covers babysitting and landing a PR.

[`plan.md`](plan.md) handles planning. It asks everything up front, gets one yes, then runs to the end. pstack has no planning skill. For work that spans phases or stacked PRs, it writes the plan with the [Multi-phase plan playbook](pstack/skills/poteto-mode/playbooks/multi-phase-plan.md). For a design question, the Prototype playbook or `/bt-stack architect` settles it in code first.

Principles are one-rule skills that `code.md` lists and the agent reads when one applies. The user rarely invokes one. They steer with the names instead, as in "apply prove it works. show me the real output." `/bt-stack principle-<name>` loads one on demand. [Guide page 8](pstack/docs/guide/08-principles.md) lists them.

## Fix a run that went wrong

| Symptom | Fix |
|---|---|
| The stack stopped applying after many turns | Type `/bt-stack` again. |
| A question got treated as the next step of the last task | Say "new task". |
| A new model choice had no effect | The rule from `/bt-stack setup-bt-stack` applies to new chats. Start one. |
| Runs cost more than expected | See the cost paragraph under Get set up. |
| A skill didn't load on its own | Name it: `/bt-stack <name>`. The stack doesn't run every skill. |
| Parallel agents overwrote each other | Give each agent its own worktree. |
| An overnight run moved but finished nothing | `/loop` needs a check that can pass or fail, not a duration. See [guide page 7](pstack/docs/guide/07-overnight.md). |
| The reply claims success from a green build | Ask for the real command, flow, stored value, or profile. That's the prove-it-works principle. |

For a run that drifts, [`help/prompting.md`](help/prompting.md) has one-line steers. [Guide page 10](pstack/docs/guide/10-recipes-and-pitfalls.md) has more pitfalls and the recipes worth copying.

## Change the stack

- To change a rule, edit the file that [`README.md`](README.md) names for it, then run `python3 scripts/check.py`.
- [`automate-me`](pstack/skills/automate-me/GUIDE.md) drafts a personal mode skill from the user's own history, to use alongside the stack.
- [`reflect`](pstack/skills/reflect/GUIDE.md) after a session turns its lessons into skill edits the user approves.
- `/bt-stack write a skill for <workflow>` runs the `build-skill` skill. The eval playbook tests a skill change blind.
- Fix a misbehaving skill in its own PR, not inside the feature work where it went wrong.

[Guide page 9](pstack/docs/guide/09-make-it-yours.md) covers each of these.

## Reply

Lead with the answer. Give at most one example prompt in a code block, adapted from [`help/recipes.md`](help/recipes.md) when one fits, then the link to that file. Keep it short unless the user asked for the whole map.
