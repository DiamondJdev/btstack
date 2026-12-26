#!/usr/bin/env bash
# chats.sh lists this project's chats from both apps, and no other project's.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(cd "$(mktemp -d)" && pwd -P)
export HOME="$tmp/home" GIT_CONFIG_GLOBAL=/dev/null
repo="$tmp/my.app"
git init -q -b main "$repo"
git -C "$repo" -c user.name=t -c user.email=t@example.com commit -q --allow-empty -m init
git -C "$repo" worktree add -q "$tmp/my.app-fix" -b fix
slug() { printf '%s' "$1" | sed 's/[^A-Za-z0-9]/-/g'; }
claude="$HOME/.claude/projects"; codex="$HOME/.codex/sessions/2026/01/01"
mkdir -p "$claude/$(slug "$repo")/s1/subagents" "$claude/$(slug "$tmp/my.app-fix")" "$claude/$(slug "$tmp/my.app-other")" "$codex"
echo '{}' > "$claude/$(slug "$repo")/main.jsonl"
echo '{}' > "$claude/$(slug "$repo")/s1/subagents/sub.jsonl"
echo '{}' > "$claude/$(slug "$tmp/my.app-fix")/worktree.jsonl"
echo '{}' > "$claude/$(slug "$tmp/my.app-other")/secret.jsonl"
meta() { echo "{\"type\":\"session_meta\",\"payload\":{\"cwd\":\"$1\"}}"; }
meta "$repo/src" > "$codex/rollout-mine.jsonl"
meta "$tmp/my.app-other" > "$codex/rollout-secret.jsonl"
touch -t 202001010000 "$claude/$(slug "$repo")/main.jsonl"
out=$("$here/chats.sh" "$repo")
fails=0
check() { if eval "$2"; then echo "PASS $1"; else echo "FAIL $1"; echo "$out"; fails=$((fails + 1)); fi; }
check "lists the project's Claude chat" 'grep -q "/main.jsonl" <<<"$out"'
check "lists chats from its worktrees" 'grep -q "/worktree.jsonl" <<<"$out"'
check "lists Codex chats started in a subfolder" 'grep -q "rollout-mine" <<<"$out"'
check "never lists another project" '! grep -q secret <<<"$out"'
check "leaves out subagent logs" '! grep -q "/sub.jsonl" <<<"$out"'
check "newest first" '[ "$(tail -1 <<<"$out" | grep -c main.jsonl)" = 1 ]'
exit "$fails"
