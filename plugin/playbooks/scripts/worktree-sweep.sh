#!/usr/bin/env bash
# Removes worktrees, and their local branches, that finished chats left behind.
# One goes only when a merged PR holds its last commit, no PR from its branch is
# open, it has no changed or untracked files, no .env or database, and no chat
# has used it for 5 days. Ignored files, such as builds, go with it.
#
# Usage: worktree-sweep.sh [--delete] [repo-path]
#   Without --delete it only prints what would go.
set -u

delete=no
case "${1:-}" in
--delete) delete=yes; shift ;;
-h|--help) sed -n '2,/^set -u/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 0 ;;
-*) echo "error: unknown option: $1" >&2; exit 2 ;;
esac
here=$(cd "$(dirname "$0")" && pwd)
repo="${1:-$(git rev-parse --show-toplevel 2>/dev/null)}"
[ -n "$repo" ] || { echo "not in a git repo; pass a repo path" >&2; exit 1; }
current=$(git rev-parse --show-toplevel 2>/dev/null)
cd "$repo" || exit 1

# One request for every PR. Without it, nothing is known to be merged.
prs=$(gh pr list --state all --limit 1000 --json number,state,headRefName,headRefOid 2>/dev/null) \
	|| { echo "warn: could not read PRs; nothing removed" >&2; exit 0; }
audit=$("$here/worktree-audit.sh" "$repo") || exit 1
printf '%s\n' "$audit" | awk -F'\t' '$4 == "clean" && $8 == "safe" {print $9}' | while read -r wt; do
	[ "$wt" = "$current" ] && continue
	branch=$(git -C "$wt" symbolic-ref --quiet --short HEAD) || continue
	head=$(git -C "$wt" rev-parse HEAD) || continue
	pr=$(jq -r --arg b "$branch" --arg o "$head" 'map(select(.headRefName == $b)) | if any(.[]; .state == "OPEN") then empty
		else first(.[] | select(.state == "MERGED" and .headRefOid == $o) | .number) end' <<<"$prs") || continue
	[ -n "$pr" ] || continue
	if git -C "$wt" ls-files -oi --exclude-standard | grep -qE '(^|/)\.env|\.(db|sqlite3?)$'; then
		echo "kept $wt: it holds a .env or a database"; continue
	fi
	if [ "$delete" = no ]; then echo "would remove $wt ($branch, PR #$pr)"; continue; fi
	# git deletes the folder before its own record of it, so a sandbox that protects
	# .git would stop it halfway. Locking writes to the same place, so try that first.
	if ! git worktree lock "$wt" 2>/dev/null; then echo "kept $wt: locked, or .git is read-only"; continue; fi
	git worktree unlock "$wt" || continue
	# No --force: git refuses a locked worktree, or one that changed since the audit.
	git worktree remove "$wt" && git branch -qD "$branch" && echo "removed $wt ($branch, PR #$pr)"
done
