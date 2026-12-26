# Build the change and clean the diff

The build playbooks share one discipline. Say what you observed, and let the playbook demand the evidence. This page shows what to put in the prompt for each common build task, then the cleanup habit that keeps diffs reviewable.

## Prompt each build playbook with what you know

A bug prompt states the symptom and asks for a reproduction first:

```text
/bt-stack this command emits two records after a retry. repro first, then fix and verify.
```

A feature prompt states the behavior and what must not change:

```text
/bt-stack add a --json flag. text output stays byte-identical. verify both forms.
```

A refactoring prompt pins behavior before structure moves:

```text
/bt-stack move parsing into one module, zero behavior change. record the current output first and prove it's unchanged after.
```

A perf prompt states the measurement, not an impression:

```text
/bt-stack startup takes 1.8s on this fixture. trace it, fix the measured cause, show me before and after.
```

Each of these routes to its playbook ([Bug fix](../../skills/poteto-mode/playbooks/bug-fix.md), [Feature](../../skills/poteto-mode/playbooks/feature.md), [Refactoring](../../skills/poteto-mode/playbooks/refactoring.md), [Perf issue](../../skills/poteto-mode/playbooks/perf-issue.md)), and the playbook supplies the steps you didn't type: reproduce before fixing, name the data shape before implementing, pin behavior before restructuring, profile before optimizing.

For sustained improvement of one number, there's the [Hillclimb playbook](../../skills/poteto-mode/playbooks/hillclimb.md). Give it the metric, a target, and a floor on attempts, and it loops one hypothesis at a time with a frozen measurement harness. It keeps wins and reverts everything else.

Both perf playbooks run [`/bt-stack:benchmark-checklist`](../../skills/benchmark-checklist/SKILL.md) on their numbers. Perf issue vets its baseline and every number after it, and Hillclimb vets its harness before freezing it. [Verify and ship](./06-verify-and-ship.md#vet-a-measured-number-with-bt-stackbenchmark-checklist) shows when to type it yourself.

Sometimes you want the cause before any fix. For a live symptom, such as a leak, an idle CPU spin, or a visual glitch, the [Runtime forensics playbook](../../skills/poteto-mode/playbooks/runtime-forensics.md) instruments the running process. For a profile you already captured, the [Trace forensics playbook](../../skills/poteto-mode/playbooks/trace-forensics.md) reads the artifact and maps the hot frame to source. Both return a diagnosis, not a fix:

```text
/bt-stack here's a cpuprofile from the slow startup. tell me where the time goes and which source lines own it. no fix yet.
```

## Write the failing test first with `/bt-stack:tdd`

When a bug has a cheap local test path, the whole prompt can be two words:

```text
/bt-stack:tdd implement
```

In context, that's enough. [`/bt-stack:tdd`](../../skills/tdd/SKILL.md) writes the smallest test that fails for the intended reason, then the fix, then reruns the test. If a test would need broad harness setup or brittle mocks, the skill says so and uses the closest executable check instead. Don't force a test where a real command is stronger evidence.

## Load the TypeScript rules by name

[`typescript-best-practices`](../../skills/typescript-best-practices/SKILL.md) turns the type-system principles into concrete rules: discriminated unions, `unknown` at boundaries, exhaustive variants, schema-derived types. It doesn't load on its own, so type `/bt-stack:typescript-best-practices` when a task touches `.ts` or `.tsx` files.

## Clean before you commit

The [handoff steps](../../../handoff.md) run the lean review in [the **deslop** skill](../../skills/deslop/SKILL.md) on every diff that has code in it, before the code review. It looks for one thing, what the diff can lose: dead code, something the codebase already has, a layer with one caller, a guard for something that can't happen, a silenced lint rule. Each cut is proved by rerunning the tests. You can ask for it any time:

```text
/bt-stack lean review this branch
```

For prose, [the **unslop** skill](../../skills/unslop/SKILL.md) is always on, so replies, docs and PR text follow it without asking. Point it at something specific when you want a rewrite:

```text
/bt-stack:unslop the readme changes
```

You'll develop your own shorthand. The stack reads intent fine from terse prompts like `unslop that, tighten it`.

## Let someone else judge the comments

An author defends its comments the way you'd defend yours. So for more than about 50 changed lines, the lean review goes to a fresh subagent that didn't write them. `/bt-stack:deslop` and `/bt-stack:no-comments` both run it.

It has a short keep list: license headers, doc comments on a public API, links that explain what code can't, and outside behavior you can't change. A comment that repeats the code goes. A comment that excuses a workaround means the code gets fixed. When a comment claims a constraint, "do not remove", the review offers to turn the claim into a type, test, or lint.

**Pitfall:** cleanup is not optional polish. A diff with narrating comments and defensive dead weight reads as unfinished to reviewers, and the extra code is where the next bug hides. If the diff feels padded, say `deslop it` before you commit, not after review calls it out.

Next: [Verify and ship](./06-verify-and-ship.md).
