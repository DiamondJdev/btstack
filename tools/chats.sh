#!/usr/bin/env bash
# List this project's Claude Code and Codex chat logs, newest first:
#   <date time>  <app>  <path to .jsonl>
# Usage: chats.sh [project-path]     Default: the current folder.
# Covers the project's folder and its git worktrees, and no other project.
# The first Claude line is usually the chat you are in. A Claude chat's
# subagent logs are in the folder named like the log, under subagents/.
set -eu
command -v jq >/dev/null || { echo "error: jq is required" >&2; exit 1; }
dir=$(cd "${1:-.}" && pwd -P)
roots=$(git -C "$dir" worktree list --porcelain 2>/dev/null | sed -n 's/^worktree //p')
[ -n "$roots" ] || roots=$dir

if stat -c %Y / >/dev/null 2>&1; then
	stamp() { stat -c '%Y' "$1"; }; day() { date -d "@$1" '+%Y-%m-%d %H:%M'; }
else
	stamp() { stat -f '%m' "$1"; }; day() { date -r "$1" '+%Y-%m-%d %H:%M'; }
fi

{
	while IFS= read -r root; do
		slug=$(printf '%s' "$root" | sed 's/[^A-Za-z0-9]/-/g')
		for f in "$HOME/.claude/projects/$slug"/*.jsonl; do
			[ -f "$f" ] && printf '%s\tclaude\t%s\n' "$(stamp "$f")" "$f"
		done
	done <<<"$roots"
	for d in "$HOME/.codex/sessions" "$HOME/.codex/archived_sessions"; do
		[ -d "$d" ] && find "$d" -name '*.jsonl' -type f
	done | while IFS= read -r f; do
		cwd=$(head -n 1 "$f" | jq -r '.payload.cwd // empty' 2>/dev/null) || continue
		while IFS= read -r root; do
			case "$cwd/" in "$root"/*) printf '%s\tcodex\t%s\n' "$(stamp "$f")" "$f"; break ;; esac
		done <<<"$roots"
	done
} | sort -rn | while IFS=$'\t' read -r ts app f; do
	printf '%s\t%s\t%s\n' "$(day "$ts")" "$app" "$f"
done
