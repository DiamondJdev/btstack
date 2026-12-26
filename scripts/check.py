#!/usr/bin/env python3
"""Fail if the stack points at a file that is not there, or Codex/Claude would list more than one skill."""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAYBOOKS = ROOT / "pstack/skills/poteto-mode/playbooks"
errors = []

extra = [p for p in ROOT.rglob("SKILL.md") if p != ROOT / "SKILL.md"]
errors += [f"nested SKILL.md shows up as its own skill: {p.relative_to(ROOT)}" for p in extra]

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
# A skill the reader creates must be named SKILL.md, or no app loads it.
for page in (ROOT / "pstack").rglob("*.md"):
    if re.search(r"skills/[^\s)`]*GUIDE\.md", re.sub(r"\]\([^)]*\)", "", page.read_text())):
        errors.append(f"{page.relative_to(ROOT)}: tells the reader to create a GUIDE.md skill")
# A name alone does not tell an agent when a principle applies.
code = (ROOT / "code.md").read_text()
for folder in (ROOT / "pstack/skills").glob("principle-*"):
    if not re.search(rf"^- `{folder.name.removeprefix('principle-')}`: \S", code, re.M):
        errors.append(f"code.md: does not say when {folder.name} applies")
gone = re.compile(r"superpowers:|ponytail:ponytail|humanizer:humanizer|pstack:")
for page in own:
    if page.name != "README.md" and gone.search(page.read_text()):
        errors.append(f"{page.name}: calls a plugin this stack replaces")

print("\n".join(errors) or "ok")
sys.exit(bool(errors))
