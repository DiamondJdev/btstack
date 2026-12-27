# Skills

Every skill you can type. Open one to see what it does, when to use it, and a prompt to copy. In Codex, type `$bt-stack` wherever a prompt says `/bt-stack`.

## architect

Sketches two different shapes for a change before any code is written: the types, the signatures, and which module owns what. It picks the one that asks callers to know the least, then stays with the work while the code fills in.

Use it when:

- The change crosses more than one function or module.
- A wrong first shape would be expensive to undo.
- You keep patching around the same design.

```text
/bt-stack:architect design the import pipeline before writing any code. i care most about how callers use it.
```

## arena

Gives several agents the same task, each in its own folder, and picks the best result. It scores the results against one checklist, starts from the strongest, and moves the best parts of the others into it.

Use it when:

- One attempt would lock in a choice you can't easily change.
- You want to compare real alternatives before you commit to one.
- You want a second opinion from another model.

```text
/bt-stack:arena this, 5 candidates. the cache key format is expensive to change later.
```

```text
/bt-stack:arena take my prompt to the arena verbatim. i want to compare their proposals with yours.
```

## automate-me

Reads your recent chats in this project, finds the habits and corrections you repeat, and drafts a personal mode skill that agents can follow. Run it again to update that skill with newer evidence.

Use it when:

- You keep telling agents the same preferences.
- Your existing mode skill no longer matches how you work.

```text
/bt-stack:automate-me
```

```text
/bt-stack:automate-me update my mode skill with everything since its last edit
```

## benchmark-checklist

Puts a performance number through seven questions before anyone relies on it, such as what limits it, whether both sides were tuned, and whether the work really ran. It answers each one from a run and returns a verdict with the range and the limiter.

Use it when:

- You're about to report a speedup or a regression.
- A benchmark will decide between two options.
- A result looks too good.

```text
/bt-stack:benchmark-checklist vet this 40% speedup before it goes in the pr description
```

## blast-radius

Looks for what a change could break outside its own diff. It finds the one or two facts the change depends on to be safe, then proves them by running real code.

Use it when:

- You want to know if a small change will break anything elsewhere.
- You don't trust a change that looks harmless.
- You want to know the risk before you merge.

```text
/bt-stack:blast-radius of the new session timeout. what could this break outside the diff?
```

## bro

Says the last reply again in plain, short language with no jargon.

Use it when:

- You don't understand the answer and want it explained in simpler words.
- The reply was right but too dense to act on.

```text
/bt-stack:bro
```

## correct

Finds the mistakes agents keep making in a repository and changes the code so the next agent can't make them. It tries architecture first, then types, then a lint or a test, and writes documentation last. Each new check has to fail on a real past mistake.

Use it when:

- You've corrected the same thing twice.
- A rule in your agent instructions keeps getting ignored.

```text
/bt-stack:correct agents keep calling the database client directly instead of going through the repository layer
```

## create-formal-verification-skill

Finds the part of your code where a bug costs the most and tests reach the least, then checks every case in a stated scope with a model checker, a prover or another verifier. It leaves behind a project skill that reruns the check.

Use it when:

- A race, a retry or an invariant matters and tests rarely hit it.
- A property must hold in every order of events.

```text
/bt-stack:create-formal-verification-skill the job lease and retry logic. a job must never run twice at once.
```

## create-verification-skill

Studies your project and writes a `verify-<app>` skill that starts the real app, uses it the way a person would, and saves the evidence. It covers web apps, command lines, services and mobile apps.

Use it when:

- Agents say a change works but have no way to use the app.
- You're setting up a project you'll work on again.

```text
/bt-stack:create-verification-skill
```

## deslop

Reviews a diff with one question: what can it lose? It looks for dead code, needless layers, copies of code you already have, and checks for things that can't happen. It leaves bugs to a code review.

Use it when:

- The diff is messy, or bigger than it should be.
- You want a lean pass before you open a PR.

```text
/bt-stack:deslop review this branch. what can we cut?
```

## figure-it-out

Designs a set of phases for work that no single playbook fits. It defines a check for done, starts with the riskiest unknown, and logs its decisions so you can review the run later.

Use it when:

- The change is large or cuts across many parts of the code.
- You'll step away and review the result afterward.

```text
/bt-stack:figure-it-out move every service onto the new config loader. done means no old callers and green tests. log your decisions.
```

## how

Traces how a part of the codebase works today and explains it. It also answers where new code should live.

Use it when:

- You're about to change code you don't know.
- You need to know which module or package owns something.

```text
/bt-stack:how do we dedupe notifications? is there an n+1 when we look up subscribers?
```

```text
/bt-stack:how does login work, and where should a new sign-in provider live?
```

## in-your-own-words

Asks the agent to restate your goal and the problem you're trying to solve. It doesn't start the work.

Use it when:

- Your request is long or messy.
- A misunderstanding would waste a long run.

```text
/bt-stack:in-your-own-words <long or messy ask>
```

## interrogate

Sends several agents to break a change or a design. A finding counts only when a command proves it, and the agent runs that command again before reporting it. It changes no code.

Use it when:

- A change is risky enough to need more than one reviewer.
- You want bugs with proof, without nitpicks.

```text
/bt-stack:interrogate the whole branch, but skeptically. no nitpicks unless it's an actual bug or regression.
```

## ketchup

Catches you up on this chat since your last message, in plain words with screenshots or small diagrams. It lists each decision that waits on you with enough detail to answer from the reply alone.

Use it when:

- You come back to a chat that kept working without you.
- You want to know what needs your answer.

```text
/bt-stack:ketchup
```

## ketchup-video

Does what `/bt-stack:ketchup` does, but shows what happened in a short video of slides with subtitles. The decisions that wait on you stay as text under it.

Use it when:

- You'd rather watch the update than read it.
- The work was visual.

```text
/bt-stack:ketchup-video
```

## maintain-formal-verification-skill

Brings a formal check back in line after the code it covers has changed. It reads each change, updates the model, runs it again, and tells you whether a failure is an outdated model or a real bug.

Use it when:

- Code that a formal check covers was changed, moved or renamed.
- The check started failing and you don't know why.

```text
/bt-stack:maintain-formal-verification-skill
```

## maintain-verification-skill

Compares a project's `verify-<app>` skill with the app as it is now. It reads the source for each feature, uses each one live, and puts the proven corrections in one PR.

Use it when:

- The app has changed since the skill was written.
- The skill's steps no longer work.

```text
/bt-stack:maintain-verification-skill
```

## no-comments

Removes useless comments that repeat the code, and lint rules that were silenced without a good reason. It keeps license headers, public API docs and notes about limits the code can't show.

Use it when:

- Generated code arrived full of comments.
- You want to know which silenced lint rules hide a real bug.

```text
/bt-stack:no-comments clean up this branch
```

## no-prose

Audits the text that agents read, such as `AGENTS.md`, rules and skills. It turns rules a machine can check into code, types, lints or tests. Then it tests the remaining text blind and deletes what doesn't help.

Use it when:

- Your agent instructions keep growing.
- You want to know which rules do anything.

```text
/bt-stack:no-prose <dir or repo>
```

## poteto-help

Answers questions about BT stack itself. It names the skill that fits, gives you a prompt to send, and links the page the answer came from. It doesn't start the work.

Use it when:

- You don't know which skill to use.
- A run went wrong and you want to know what to say.

```text
/bt-stack:poteto-help which skill should i use to review this branch?
```

## recall

Rebuilds your recent work on a topic from your chats, and checks it against Git, pull requests and issues. It returns a short brief with the state of each thread and the next step.

Use it when:

- You don't remember what you were doing on a topic last week.
- You start a fresh chat that lacks the earlier context.

```text
/bt-stack:recall catch me up on the export work from last week
```

## reflect

Reads the current chat for lessons that will still matter in six months and matches each one to a skill it should change. It shows you the edits and waits for your approval.

Use it when:

- A session took too long or went wrong in a way that could repeat.
- You just corrected something a skill should have known.

```text
/bt-stack:reflect that took way too long. capture what we learned so the next run doesn't repeat it.
```

## reframe

Teaches you 8 to 12 expert terms for what you're building, with a checked link for each. It adds useful words from neighboring fields, then rewrites your description with them.

Use it when:

- You have a vague idea and don't know the right words for it.
- Your searches and prompts keep missing the point.

```text
/bt-stack:reframe the settings page saves some fields right away and others only on submit, and people lose edits.
```

## setup-bt-stack

Asks for a reasoning budget, matches a model to each role in the stack, and saves the choice. The choice applies to new chats.

Use it when:

- You've just installed the stack.
- Runs cost more than you want.
- A new model came out.

```text
/bt-stack:setup-bt-stack
```

## sharpen

Rewrites a prompt so it asks for deeper work, without making the task bigger. It adds what a top professional would do, the sources and methods they would use, and an outside check that the result is right.

Use it when:

- You're about to send an important prompt.
- Earlier answers were correct but shallow.

```text
/bt-stack:sharpen write a migration guide for the v2 config format.
```

## show-me-your-work

Keeps a decision log during a long run. Each row records a choice, the reason, the evidence and the result. You can ask for a review of it afterward.

Use it when:

- An agent will work while you're away.
- Someone needs to check how a result was reached.

```text
/bt-stack:show-me-your-work catch me up on what you did last night
```

## swarm

Splits work across many agents at once, or races them on the same task, and returns one report.

Use it when:

- The same check has to run over many packages or files.
- The parts don't depend on each other.

```text
/bt-stack:swarm check every package under packages/ against its check.sh. one worker per package. one report.
```

## tdd

Fixes a bug by writing a small failing test first, then changing the code until it passes. It skips the test when a useful one would be slow or fragile, and picks the next best check.

Use it when:

- The bug has a cheap local test.
- You want proof that the bug can't come back unnoticed.

```text
/bt-stack:tdd the date parser accepts february 30. write the failing test first, then fix it.
```

## teach

Explains a change or a part of the system in plain language: what it is, how it works, and why it was built that way. It builds up diagrams one part at a time and goes deeper when you ask.

Use it when:

- You need to understand something well enough to review or defend it.
- A summary wasn't enough.

```text
/bt-stack:teach me how this PR changes retries. convince me it fixes the cause and not the symptom.
```

## technical-writing

Writes or reviews documentation to one standard. It picks a type of page first, such as a tutorial or a reference, then applies rules for clear sentences and instructions.

Use it when:

- You're writing a README, a guide, an RFC or a PR description.
- You want existing docs reviewed.

```text
/bt-stack:technical-writing review the readme changes
```

## typescript-best-practices

Applies a set of TypeScript rules to the code being read or edited. They cover types that rule out bad states, checking outside data where it comes in, and avoiding casts.

Use it when:

- The work touches `.ts` or `.tsx` files.
- Type errors are being hidden with `any` or `as`.

```text
/bt-stack:typescript-best-practices tighten the types in src/billing
```

## unslop

Rewrites text in plain English and removes the habits that make it sound machine-written. The stack already applies it to every reply.

Use it when:

- You want writing that sounds less like AI.
- You want it applied to one file or message.

```text
/bt-stack:unslop clean up the release notes in CHANGELOG.md
```

## why

Finds out why code is the way it is from commits and PR discussions. It quotes the record, marks its own guesses, and says what the record doesn't answer.

Use it when:

- Old code looks weird, and you want to know if it was written that way on purpose.
- You need to know where a number or a limit came from.

```text
/bt-stack:why was the retry limit set to five? does the reason still hold?
```
