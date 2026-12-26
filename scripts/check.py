#!/usr/bin/env python3
"""Fail if the stack points at a file that is not there, or Codex/Claude would list more than one skill."""
import re, sys
from pathlib import Path

import link_commands

ROOT = Path(__file__).resolve().parent.parent
PLAYBOOKS = ROOT / "pstack/skills/poteto-mode/playbooks"
errors = []

extra = [p for p in ROOT.rglob("SKILL.md") if p != ROOT / "SKILL.md" and ROOT / "plugin/skills" not in p.parents]
errors += [f"nested SKILL.md shows up as its own skill: {p.relative_to(ROOT)}" for p in extra]

errors += [f"{p}: out of date, run scripts/link_commands.py" for p in link_commands.stale()]

own = [p for d in ("", "tools", "help") for p in (ROOT / d).glob("*.md")]
for page in own:
    for ref in re.findall(r"`((?:pstack|tools|scripts|licenses)/[^`\s<>*]+|[a-z-]+\.md)`", page.read_text()):
        if not any((base / ref).exists() for base in (ROOT, PLAYBOOKS)):
            errors.append(f"{page.name}: missing {ref}")
# Examples inside these guides link to files that belong to the reader's project.
for page in (ROOT / "pstack").rglob("GUIDE.md"):
    for ref in re.findall(r"\]\((\.\./[^)#\s]+)", page.read_text()):
        if not (page.parent / ref).exists():
            errors.append(f"{page.relative_to(ROOT)}: broken link {ref}")
guide = list((ROOT / "pstack/docs/guide").glob("*.md"))
for page in own + guide:
    for ref in re.findall(r"\]\(([^)#\s]+)", page.read_text()):
        if not ref.startswith("http") and not (page.parent / ref).exists():
            errors.append(f"{page.relative_to(ROOT)}: broken link {ref}")
def anchors(text):
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in re.findall(r"^#+ (.+)$", text, re.M)}
for page in own + guide:
    for file, tag in re.findall(r"\]\(([^)#\s]*)#([^)\s]+)\)", page.read_text()):
        target = page.parent / file if file else page
        if not file.startswith("http") and target.exists() and tag not in anchors(target.read_text()):
            errors.append(f"{page.relative_to(ROOT)}: broken heading link {file}#{tag}")
# A skill the reader creates must be named SKILL.md, or no app loads it.
for page in (ROOT / "pstack").rglob("*.md"):
    if re.search(r"skills/[^\s)`]*GUIDE\.md", re.sub(r"\]\([^)]*\)", "", page.read_text())):
        errors.append(f"{page.relative_to(ROOT)}: tells the reader to create a GUIDE.md skill")
# A name alone does not tell an agent when a principle applies.
code = (ROOT / "code.md").read_text()
for folder in (ROOT / "pstack/skills").glob("principle-*"):
    if not re.search(rf"^- `{folder.name.removeprefix('principle-')}`: \S", code, re.M):
        errors.append(f"code.md: does not say when {folder.name} applies")
# This stack runs in Claude Code and Codex only.
cursor = re.compile(r"\bCursor\b|\.cursor\b|cursor-|\.mdc\b|\bAskQuestion|generalPurpose|agent-transcripts|[Gg]emini|[Gg]rok|"
                    r"claude-(?:opus|fable|sonnet|haiku)-\d|[Bb]ugbot|\borigin pr\b|Origin's|app table|apps\.md|run_in_background|"
                    r"cloud_base_branch|cloud agent|update_state|Custom Mode|create-skill\b|comment-sicko|poteto-agent|\*\*poteto-mode\*\*")
skip = {ROOT / "README.md", ROOT / "docs/pstack-audit.md", ROOT / "scripts/check.py"}
for page in [p for ext in ("md", "sh", "ts", "json") for p in ROOT.rglob(f"*.{ext}")]:
    if page in skip or "node_modules" in page.parts or "licenses" in page.parts:
        continue
    for n, line in enumerate(page.read_text().splitlines(), 1):
        if found := cursor.search(line):
            errors.append(f"{page.relative_to(ROOT)}:{n}: Cursor-only name: {found[0]}")
gone = re.compile(r"superpowers:|ponytail:ponytail|humanizer:humanizer|pstack:")
for page in own:
    if page.name != "README.md" and gone.search(page.read_text()):
        errors.append(f"{page.name}: calls a plugin this stack replaces")

print("\n".join(errors) or "ok")
sys.exit(bool(errors))
