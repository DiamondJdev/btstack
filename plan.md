# Plan

All the asking happens here, at the start. Once the goal is agreed you run to the end without checking in.

**Skip the grill** when the request already says what done looks like. State the goal and the smallest change that meets it, then go.

## 1. Look

Read the code, files and past decisions the request touches. Facts are your job. Never ask for something you can look up or try.

## 2. Grill

Treat the design as a tree: some decisions depend on others. Ask, in one round, every decision that is open now and does not depend on another open one. Five at most, the ones that change the most first.

```
**Q1. <decision>** <what hangs on it, and the real choices>
→ My pick: <answer, and why>
```

Then stop and wait. The answers open or close branches, so work out the next round from them. The user may answer "your picks" and move on.

Ask about goals, users, scope, taste, and what would make this a failure. Push on weak spots: the vague word, the case nobody mentioned, the cheaper version, whether it should exist. If running something could settle a question, build it per `pstack/skills/poteto-mode/playbooks/prototype.md` and bring the result.

The grill is over when nothing that matters is silently assumed.

## 3. Agree

Write this back and get one yes:

- **Goal**: what will be true when it is done
- **Not doing**
- **Decisions**: each one, with yours marked
- **Proof**: the exact checks that will show it works, run the way a user would use it
- **Will ask before**: anything from the ask list in `SKILL.md` that this work reaches

## 4. Shape and split

For code that crosses a function boundary, sketch it per `pstack/skills/architect/GUIDE.md`. For work bigger than one PR, write the plan file per `pstack/skills/poteto-mode/playbooks/multi-phase-plan.md`, in `docs/plans/`. The yes in step 3 is the go, so skip that playbook's stop.

## 5. Run

Move to `code.md`. Settle new questions yourself and keep a list of what you decided. Come back early only when a finding breaks the agreed goal.
