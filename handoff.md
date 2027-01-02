# Hand off finished work

Docs current, reviews done, proof in hand, PR open. No approval step. Merging is the user's.

## 1. Is there anything to hand off?

Another agent gave you this task: this comes first. If it told you to open a PR, `worker.md` says which steps to follow. If not, say "Delegate: no handoff", repeat your whole report, because your parent sees only your last message, and stop.

Otherwise, answer in one line and stop, with no tool calls, if any of these is true:

- The task isn't done. Say what you are waiting for.
- You changed no files in this chat. The changes were already there.
- The user said no PR, no commit, or "not now", and nothing has finished since.

## 2. Clean up

`<base>` is `origin/HEAD` if set, else `main` or `master`. Read `git diff <base>...HEAD` and `git status`.

- Only this task's files go in. Leave changes you did not make where they are, and mention them.
- One PR is one task. Two tasks means two branches.
- Update any README, `docs/`, CLAUDE.md or comment that this work made wrong.
- No secrets in the diff.

## 3. Review

Skip to step 4 if every changed file is a doc.

1. **Lean first**, per `plugin/skills/deslop/SKILL.md`, and apply the cuts that hold. Cutting comes first so the next review sees the final code.
2. **Then `code-review`**, args `medium <branch>`. If changes are uncommitted, args `medium`. In Codex or another app without that skill, use `delegate_task` with a Claude model in this checkout: "You are a review delegate. In `<cwd>`, run the `code-review` skill with args `<args>`. Change no files. Return its output exactly as reported." Never replace it with your own read.
3. Fix every finding in files or behavior this work changed, then rerun the affected tests. A review that couldn't run gets reported, not skipped quietly.
4. Risky diffs (auth, money, data, concurrency) also get `plugin/skills/interrogate/SKILL.md`.

## 4. Prove it

Run the project's tests, build and lint. Use the change the way a user would, at the final commit. A failure gets fixed or goes in the PR as failing.

## 5. Out-of-scope problems

Never fix them in this branch. One item each: what is wrong, `file:line`, a suggested branch.

- **T3 Code** (`t3_thread_launch` exists): run `echo $T3CODE_THREAD_ID`. If it starts with `mcp:launch:`, or the Stop hook said an agent launched this thread, launch nothing. Otherwise launch up to 3 threads per chat, each with a worktree on `origin/<default>` and `startFromOrigin: true`.
- **Claude desktop** (`start_session` exists): one session each, on a new branch.
- **Anywhere else**: list them in your reply.

## 6. Commit and open the PR

1. On the default branch, make a branch first, where "Where to work" in `code.md` says. Never push to the default branch.
2. Small commits that each work. A bug's failing test comes before its fix. `<type>: <description>`, type one of feat, fix, refactor, docs, test, chore, perf, ci.
3. No GitHub remote: stop after the commit and say so.
4. Push with `-u`. If the branch has a PR, update it. If not, open one that is ready for review, not a draft. In T3 Code, link it with `link_pull_request`.
5. Follow-up work that builds on an open PR gets its own PR, based on that PR's branch. Do not grow the first one. Work that does not build on it starts from the default branch.

The PR title follows the commit format. The body takes one minute to read, under 40 lines, in **unslop** prose, written per `plugin/skills/technical-writing/SKILL.md`. So are commit messages and any docs you changed. Drop empty sections:

- **Why**: the problem, and what is true now
- **What changed**: a few lines
- **Tradeoffs**: only what a reviewer would ask about
- **Blast radius**: what else this could break, and how you know it didn't
- **Verification**: what you ran and what it showed, and what you did not run
- **Review**: what each review found and what you did about it, counts plus anything left open
- **Follow-ups**: the out-of-scope items and where each went

Long logs and full review output go in a PR comment, linked from the body.

## 7. Reply

The PR link, what works now, the proof, and anything still open. End with the one thing only the user can do, usually the merge.

## 8. Clean up

Do this without being asked. Never ask the user to say when a PR merges.

1. Before the reply in step 7, save any proof worth keeping. Then delete what this chat and its subagents made that can be rebuilt or is no longer needed: builds, environments, test copies, containers, images and temporary files. Use the project's cleanup command if it has one, with the option that deletes. Keep the worktree and branch while the PR is open.
2. Call `watch_pull_request` with `until: "checks"` on every PR you opened or pushed to, and fix what fails. Then hand back the way the app says, even if that ends the watch.
3. If this chat sees the PR merge, check that it includes your last commit, then remove the worktree and local branch. If it doesn't see the merge, a later chat removes them with the sweep in "Where to work" in `code.md`.
4. Keep uncommitted or unmerged work, anything in use, anything another open PR needs, the folder this chat runs in, and everything you did not make. Only the sweep may remove another chat's worktree. If you can't tell, keep it.
5. Say in the reply what you removed and what you kept.

No PR: do steps 1, 4 and 5 when the task is done, and keep any worktree or branch with unmerged work. PR closed without merging: keep its worktree and branch, and delete the rest.
