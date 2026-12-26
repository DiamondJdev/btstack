# Lean review

One question: what can this diff lose? Bugs belong to `code-review`, not here.

**Scope**: what the user names, else the branch against its base, uncommitted changes included.

## Who looks

The author defends their own code. For more than about 50 changed lines, give this file and the scope to one fresh subagent and nothing about why the code is the way it is. It reports and edits nothing. Under that, do it yourself.

## What to find

Read enough around the diff to know what already exists. Tag each finding:

- `delete:` dead code, an unused option, a guess about the future
- `reuse:` the codebase already has it. Name it.
- `stdlib:` or `native:` the language or platform has it. Name it.
- `yagni:` an interface with one implementation, a layer with one caller, a setting nobody sets
- `shrink:` the same logic in fewer lines. Show them.
- `guard:` a check or try/catch for something that cannot happen on a trusted path, or an `any` that hides a type error
- `silenced:` an `eslint-disable`, `@ts-ignore`, `@ts-expect-error` or similar. Look up the rule. If it catches real bugs, fix the code and drop the line. Keep it only when the rule is wrong here or about style.
- `nest:` depth that early returns remove
- `comment:` one that repeats the code, marks a section, or excuses a workaround. A workaround comment means fix the code. One that forbids a change to our own code ("do not remove") goes too: offer the cheapest type, test or lint that enforces it, and list the rule as open if nobody takes the offer.
- `trace:` a reader has to hop through layers or remember hidden state to follow it

Leave alone: input checks at the edges, error handling that prevents data loss, security, accessibility, the test that proves the change, license headers, public API docs, `ponytail:` notes, links to an issue or RFC that explain a limit code cannot show, and comments about outside behavior we cannot change.

One line each: `<file>:L<line>: <tag> <what goes>. <what replaces it>.`
End with `net: -<N> lines possible.` If there is nothing, say `Lean already. Ship.`

## Prove the cuts

A cut is only a guess until the tests pass without it. When you are applying them, make each cut, rerun the affected tests, and put back any that changes behavior. No test covers it: run the code before and after and compare.

Asked only to review: report and stop.
