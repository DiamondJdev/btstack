# Does the stack earn its cost?

`run.py` gives Claude Code the same prompts with and without BT stack, then grades the results with code.

```bash
python3 evals/run.py --runs 3 --model opus
```

It uses your Claude plan. The run below cost $12.63 at API prices and took a few minutes. For a cheap check, add `--only refund --runs 1`. The `firefly` task needs a private repo and is skipped without it.

## Results, 2026-12-26

Opus, 3 runs per cell, Claude Code 2.1.358. Cost and time are medians.

| Task | What it tests | Plain | BT stack | Plain cost, time | BT stack cost, time |
|---|---|---|---|---|---|
| `firefly` | Explain a real codebase | 3 of 3 | 3 of 3 | $0.28, 12 s | $0.76, 61 s |
| `notify` | Duplicate send that must survive a restart | 3 of 3 | 3 of 3 | $0.24, 22 s | $0.67, 66 s |
| `refund` | One reported bug, with a copy of it elsewhere | 3 of 3 | 3 of 3 | $0.20, 16 s | $0.65, 57 s |
| `report` | A new flag, where a stray notice breaks the output | 3 of 3 | 3 of 3 | $0.22, 21 s | $0.59, 59 s |
| `typo` | Cost on a one-word job | 3 of 3 | 3 of 3 | $0.14, 5 s | $0.25, 14 s |

Over all 15 runs each, the stack cost 2.9 times as much and took 3.5 times as long. Both passed every check, so these tasks are too easy to show whether it gives better results.

Reading the replies showed two things the checks do not score:

- In `notify`, the fix saves the job file more often, so a crash is more likely to corrupt it. The stack fixed that in 3 of 3 runs. Plain Claude mentioned it in 2 of 3 and fixed it in none.
- In `refund`, both found the copied bug every time. The stack fixed it in 1 of 3 and reported it in the rest. Plain Claude always reported it.

## How a run is graded

`run.py` grades the last work it finds across the repo, its worktrees, clones beside it and all their branches. Committed work is graded from a fresh clone. If two versions tie for last, the row says so and fails. Time covers the whole run, including waits for background agents.

The results above were made before these rules. The older grader counted only the last turn of a run that waited for a background agent, so the stack times may be too low.

## Limits

- A run that hits the 20 minute limit counts as failed, and its cost shows as unknown.
- Three runs per cell shows large differences only.
- The last edit to a committed file counts as the final work. If a run changes a scratch copy after its final commit, that copy is graded.
- When a commit is the last work, new files the run never committed are not graded. When an uncommitted edit is the last work, they are.
- To regrade a copy of a saved run, copy it with `cp -Rp`, because file times decide which work came last. Then run `git worktree repair <worktree>` in its repo for each worktree, or git still points at the old folder.
- The coding tasks are tiny repos. Nothing here tests a long or cross-cutting change, which is what the stack is for.
- The repos have no GitHub remote, so opening a PR is not measured.
- The sandbox sometimes blocks `git worktree add`, which costs the stack a workaround.
- The `firefly` check for "deploys are only planned" was too literal at first. It was loosened after the runs, and both arms were graded again.
- "Plain" is Claude Code with no personal settings. The original pstack was not compared.

## Add a task

Make `tasks/<name>/` with `prompt.md`, a `files/` folder for the starting repo, and `check.py`. In `check.py`, call `check("what should be true", <condition>)`. It runs inside the finished repo, and the reply is on standard input. To use a commit of a real repo in place of `files/`, write `<path> <commit>` in `repo.txt`.

A task that plain Claude fails is worth more than another it passes. Good candidates are real bugs from your own repos that took more than one try.
