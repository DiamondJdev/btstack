#!/usr/bin/env bash
# A merged, clean worktree is "safe" only when no recent chat used it, in any app the stack installs into.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(cd "$(mktemp -d)" && pwd -P)
export HOME="$tmp/home" GIT_CONFIG_GLOBAL=/dev/null
mkdir -p "$HOME"
git init -q -b main "$tmp/repo"
cd "$tmp/repo"
git -c user.name=t -c user.email=t@example.com commit -q --allow-empty -m init
for n in claude codex opencode unused; do git worktree add -q "$tmp/$n" -b "$n"; done
fails=0
expect() { # <worktree> <bucket> <label>
	got=$("$here/worktree-audit.sh" -b main "$tmp/repo" 2>/dev/null | awk -F'\t' -v w="$tmp/$1" '$9==w {print $8}')
	if [ "$got" = "$2" ]; then echo "PASS $3"; else echo "FAIL $3: got '$got', want '$2'"; fails=$((fails + 1)); fi
}
expect unused review "no chat logs found: nothing is called safe"
mkdir -p "$HOME/.claude/projects/-other-project" "$HOME/.codex/sessions/2026/01/01"
echo "{\"type\":\"user\",\"cwd\":\"$tmp/claude\"}" > "$HOME/.claude/projects/-other-project/a.jsonl"
echo "{\"type\":\"session_meta\",\"payload\":{\"cwd\":\"$tmp/codex\"}}" > "$HOME/.codex/sessions/2026/01/01/rollout-a.jsonl"
expect claude verify-recent-chat "a Claude Code chat used it"
expect codex verify-recent-chat "a Codex chat used it"
mkdir -p "$HOME/.local/share/opencode"
printf 'SQLite\0\0{"path":{"cwd":"%s"}}\0' "$tmp/opencode" > "$HOME/.local/share/opencode/opencode.db"
expect opencode verify-recent-chat "an OpenCode chat used it"
expect unused safe "no chat used it"
mkdir -p "$HOME/.config/manicode"
expect unused review "Freebuff chats are not searched: nothing is called safe"
exit "$fails"
