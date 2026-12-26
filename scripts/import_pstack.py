#!/usr/bin/env python3
"""Rebuild pstack/ from an upstream Claude Code copy of pstack.

usage: import_pstack.py <dir holding upstream skills/>
Get one with: git clone --depth 1 https://github.com/cursor/plugins, then
harness/pstack/claude-code. Nothing in pstack/ is hand-edited, so review the
result with `git diff` and run check.py before you commit.
"""
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pstack"
# Replaced by this repo's own files. Links to them land on a one-line pointer.
REPLACED = {
    "skills/poteto-mode/SKILL.md": "code.md",
    "skills/poteto-mode/worker.md": "worker.md",
    "skills/poteto-mode/playbooks/opening-a-pr.md": "handoff.md",
    "skills/unslop/SKILL.md": "style.md",
    "docs/harness/claude-code.md": "apps.md",
}
DROPPED = ("make-bot-ui", "poteto-help", "setup-pstack", "test")  # test: 4 MB of statechart fixtures


def rewrite(text):
    # GUIDE.md, because Codex would list every nested SKILL.md as its own skill.
    text = re.sub(r"(?<=/)SKILL\.md", "GUIDE.md", text)
    text = text.replace("leaf SKILL.md", "leaf GUIDE.md")
    text = text.replace(
        "In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md)",
        "Read [the app table](../../../apps.md)",
    )
    return text.replace("cursor-team-kit", "bt-stack")


def main(src):
    if not (src / "skills/poteto-mode/SKILL.md").is_file():
        sys.exit(f"{src} is not a pstack copy: skills/poteto-mode/SKILL.md is missing")
    for name in REPLACED:
        if not (src / name).is_file():
            sys.exit(f"upstream moved {name}: update REPLACED before importing")
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(src / "skills", OUT / "skills", ignore=shutil.ignore_patterns(*DROPPED))
    for path in [p for p in OUT.rglob("*.md") if p.is_file()]:
        path.write_text(rewrite(path.read_text()))
        if path.name == "SKILL.md":
            path.rename(path.with_name("GUIDE.md"))
    for name, target in REPLACED.items():
        path = OUT / name.replace("SKILL.md", "GUIDE.md")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"Replaced in this stack. Read `{ROOT.name}/{target}` instead.\n")
    print(f"imported {len(list(OUT.glob('skills/*')))} pstack skills. Now run check.py")


if __name__ == "__main__":
    main(Path(sys.argv[1])) if len(sys.argv) == 2 else sys.exit(__doc__)
