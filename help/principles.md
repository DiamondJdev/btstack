# Principles

Every principle by name. Open one for the rule, when it applies, and a line that steers an agent with it. You can also load one on demand with `/bt-stack:principle-<name>`.

## attack-the-premise

After two or more fixes built on the same idea have failed, write that idea down in one sentence and test it before trying another fix.

Use it when:

- Several fixes in a row have failed the same check.
- The agent keeps adjusting one theory.

```text
apply attack the premise. what did every failed fix assume? test that first.
```

## boundary-discipline

Check data where it enters the system, such as a request, a file or a command line. Inside that edge, trust the types and keep the logic in plain functions.

Use it when:

- The same validation shows up in many places.
- Framework code is mixed into business logic.

```text
apply boundary discipline. validate the webhook once where it arrives and delete the checks further in.
```

## build-the-lever

Write the script that does the work or proves it, so anyone can run it again. Do the first item by hand, then make the tool match it.

Use it when:

- The agent is about to make many similar edits by hand.
- You want a check you can rerun.

```text
build the lever. write a script for this migration and show me it reproduces the one you did by hand.
```

## encode-lessons-in-structure

Turn a rule you've repeated into a lint, a check or a script. Text that asks for the behavior is the fallback.

Use it when:

- You're writing the same instruction a second time.
- A written rule keeps being missed.

```text
encode this lesson in structure. make it a lint, and don't add another line to agents.md.
```

## exhaust-the-design-space

Build two or three different versions of a new design and compare them side by side before choosing.

Use it when:

- Nothing like this exists in the product yet.
- The choice depends on how it feels to use.

```text
exhaust the design space. build three versions of the picker and show me screenshots of each.
```

## experience-first

Choose the better result for the person using it over the easier code. Ship fewer features and finish them well.

Use it when:

- Scope or product tradeoffs come up.
- The easy version makes the user do more.

```text
experience first. cut the options nobody needs and get the main flow right.
```

## explain-the-number

Before trusting a measurement, name what limits it and rule out that it measured something else. Keep the run count and the spread with it.

Use it when:

- Someone reports a speedup, a slowdown or a score.
- A number is about to decide something.

```text
explain the number. what limits it, and did the work really run?
```

## fix-root-causes

Reproduce the problem, trace it to the first place the system went wrong, and fix it there. A guard counts as a fix only when the state it handles is legitimate.

Use it when:

- The proposed fix is a retry, a null check or a swallowed error.
- The same bug has come back.

```text
fix the root cause. how did that record get a null owner in the first place?
```

## foundational-thinking

Settle the main data structures before writing logic, and decide what happens when two actors change the same thing.

Use it when:

- New logic is about to start without agreed types.
- The order of the work isn't clear.

```text
apply foundational thinking. show me the core types and who writes to each before any logic.
```

## guard-the-context-window

Send bulk reading to subagents and keep only their findings in the main chat.

Use it when:

- The task needs long logs or many files.
- A chat is getting slow or forgetting things.

```text
guard the context window. have a subagent read the logs and bring back only what matters.
```

## laziness-protocol

Prefer deleting code, and make the smallest change that solves the problem.

Use it when:

- A diff is growing past the request.
- The agent wants to add a layer or an option for later.

```text
apply the laziness protocol. what's the smallest diff that fixes this?
```

## make-operations-idempotent

Design each operation so running it twice, or after a crash, ends in the same state.

Use it when:

- A job, a script or a queue can retry.
- A half-finished run leaves things behind.

```text
make this idempotent. what happens if it crashes after step two and runs again?
```

## migrate-callers-then-delete-legacy-apis

Move every caller to the new internal API and delete the old one in the same piece of work.

Use it when:

- A new API is about to sit beside the old one.
- No outside users depend on the old behavior.

```text
migrate the callers, then delete the old api in this pr. no compatibility wrapper.
```

## minimize-reader-load

Reduce the layers and hidden state a reader has to follow. Inline wrappers with one caller and keep state in the smallest scope.

Use it when:

- You have to open five files to answer one question.
- A value can change from many places.

```text
minimize reader load. inline the wrappers that have one caller.
```

## model-the-domain

Put a rule that repeats across the code into one structure, such as a state machine, a typed model or a lookup table.

Use it when:

- An if/else chain is about to get another branch.
- Two flags have to stay in sync.

```text
model the domain. replace these booleans with one status type.
```

## never-block-on-the-human

Go ahead with work that can be undone, and show the result. Stop only for things that can't be undone and for product direction.

Use it when:

- The agent keeps asking permission for small steps.
- You want progress while you're away.

```text
never block on the human. pick the sensible option, do it, and show me.
```

## outcome-oriented-execution

Aim a planned rewrite at its final design. Accept planned breakage between checkpoints and skip temporary compatibility code.

Use it when:

- A migration has clear phases.
- Temporary shims are piling up.

```text
outcome-oriented execution. go straight to the target layout and prove it at the end of each phase.
```

## prove-it-works

Check the real result before saying a task is done: run the feature, read the stored value, look at the diff. A passing build isn't proof.

Use it when:

- The agent says it's done because the code compiles.
- You need evidence you can see.

```text
apply prove it works. run the real import flow and show me the written records.
```

## redesign-from-first-principles

When a new requirement arrives, work out what you'd build if it had been there from the start. Then get there in steps.

Use it when:

- A new requirement is about to be bolted on.
- A special case doesn't fit the current design.

```text
redesign from first principles. what would this look like if we'd had teams from day one?
```

## separate-before-serializing-shared-state

Give each agent or process its own file, branch or key before reaching for a lock. Merge the results where they're read.

Use it when:

- Two workers might write the same thing.
- Someone suggests a lock.

```text
separate before serializing shared state. give each attempt its own worktree, no locks.
```

## sequence-verifiable-units

Break work into small steps that each end in a check, and don't move on until that check passes.

Use it when:

- A migration or a sweep has many similar edits.
- You want commits a reviewer can follow.

```text
sequence this into verifiable units. one package at a time, tests green before the next.
```

## subtract-before-you-add

Remove dead code and unused checks first, then build on what's left.

Use it when:

- A feature is about to land on top of old code.
- There are already several ways to do the same thing.

```text
use subtract before you add. delete the obsolete adapters first, then design what's left.
```

## test-behavior-not-implementation

Test what users of the code can observe. A good test fails when the behavior breaks and survives a change to the internals.

Use it when:

- Tests break on every refactor.
- Tests pass while the feature is broken.

```text
test behavior, not implementation. assert the saved invoice, not which helper was called.
```

## type-system-discipline

Use types to make bad states impossible to write. Parse outside data once, then pass the typed value around.

Use it when:

- You're designing types or a function signature.
- Two ids of the same type can be swapped by mistake.

```text
apply type system discipline. make an unpaid order with a receipt impossible to represent.
```
