#!/usr/bin/env bash
# The sweep removes only clean, unused worktrees whose own last commit is in a merged PR.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(cd "$(mktemp -d)" && pwd -P)
trap 'chmod -R u+w "$tmp"; rm -rf "$tmp"' EXIT
export HOME="$tmp/home" GIT_CONFIG_GLOBAL=/dev/null PRS="$tmp/prs.json"
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.com GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.com
unset XDG_DATA_HOME FREEBUFF_CONFIG_DIR
mkdir -p "$HOME/.claude/projects/p" "$tmp/bin"

# Stands in for GitHub: PRs live in $PRS, and a missing file is a failed request.
cat > "$tmp/bin/gh" <<'GH'
#!/usr/bin/env bash
[ -f "$PRS" ] || exit 1
cat "$PRS"
GH
chmod +x "$tmp/bin/gh"; export PATH="$tmp/bin:$PATH"

git init -q -b main "$tmp/repo"; cd "$tmp/repo"
printf '.env\nbuild/\n' > .gitignore; git add .; git commit -qm init
git update-ref refs/remotes/origin/main main
prs='[]'
for n in merged later open closed reopened untracked edited secret recent locked readonly current; do
	git worktree add -q "$tmp/$n" -b "$n"; git -C "$tmp/$n" commit -q --allow-empty -m "$n"
	state=MERGED; case $n in open) state=OPEN ;; closed) state=CLOSED ;; esac
	prs=$(jq --arg n "$n" --arg s "$state" --arg o "$(git rev-parse "$n")" \
		'. + [{number: (length + 1), state: $s, headRefName: $n, headRefOid: $o}]' <<<"$prs")
done
# A second, open PR from the same branch.
prs=$(jq '. + [(.[] | select(.headRefName == "reopened") | .state = "OPEN" | .number = 99)]' <<<"$prs")
echo "$prs" > "$PRS"
git -C "$tmp/later" commit -q --allow-empty -m "after the merge"
echo x > "$tmp/untracked/note"; echo x >> "$tmp/edited/.gitignore"; echo KEY=1 > "$tmp/secret/.env"
mkdir "$tmp/merged/build"; echo x > "$tmp/merged/build/out"
git worktree lock "$tmp/locked"
chmod a-w .git/worktrees/readonly # as in a sandbox that protects .git
echo "{\"cwd\":\"$tmp/recent\"}" > "$HOME/.claude/projects/p/a.jsonl"

fails=0
ok() { if eval "$2"; then echo "PASS $1"; else echo "FAIL $1"; fails=$((fails + 1)); fi; }
sweep() { (cd "$tmp/current" && "$here/worktree-sweep.sh" "$@" 2>/dev/null) || true; }

out=$(sweep)
ok "the preview names the merged worktree" '[[ "$out" == *"$tmp/merged"* ]]'
ok "the preview deletes nothing" '[ -d "$tmp/merged" ]'
mv "$PRS" "$PRS.off"; sweep --delete >/dev/null
ok "GitHub can't be read: nothing is deleted" '[ -d "$tmp/merged" ]'
mv "$PRS.off" "$PRS"; sweep --delete >/dev/null
ok "a merged, clean, unused worktree goes, builds included" '[ ! -e "$tmp/merged" ]'
ok "its local branch goes" '! git show-ref -q --verify refs/heads/merged'
for n in later open closed reopened untracked edited secret recent locked readonly current; do
	ok "kept: $n" '[ -d "$tmp/$n" ] && git show-ref -q --verify "refs/heads/$n"'
done
exit "$fails"
