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
    "skills/poteto-help/SKILL.md": "poteto-help.md",
    "skills/setup-pstack/SKILL.md": "setup-bt-stack.md",
}
DROPPED = ("make-bot-ui", "test")  # test: 4 MB of statechart fixtures
PUBLIC = "https://github.com/cursor/plugins/blob/main/pstack/"


def guide_links(text):
    """GUIDE.md, because Codex would list every nested SKILL.md as its own skill.

    Links only: a path in plain text names a skill the reader creates, which must stay SKILL.md."""
    return re.sub(r"(\]\([^)\s]*/)SKILL\.md", r"\1GUIDE.md", text)


def rewrite(text):
    text = guide_links(text)
    text = text.replace(
        "In Claude Code, read [the Claude Code adapter](../../docs/harness/claude-code.md)",
        "Read [the app table](../../../apps.md)",
    )
    return text.replace("cursor-team-kit", "bt-stack")


def link_dropped(page):
    """A guide link to something not copied here goes to Lauren's public copy."""
    def fix(m):
        path, _, anchor = m[1].partition("#")
        if (page.parent / path).exists():
            return m[0]
        target = (page.parent / path).resolve().relative_to(OUT)
        public = PUBLIC + str(target).replace("GUIDE.md", "SKILL.md")
        return f"]({public}{'#' + anchor if anchor else ''})"
    page.write_text(re.sub(r"\]\((\.\.?/[^)\s]+)\)", fix, page.read_text()))


def main(src):
    if not (src / "skills/poteto-mode/SKILL.md").is_file():
        sys.exit(f"{src} is not a pstack copy: skills/poteto-mode/SKILL.md is missing")
    for name in REPLACED:
        if not (src / name).is_file():
            sys.exit(f"upstream moved {name}: update REPLACED before importing")
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(src / "skills", OUT / "skills", ignore=shutil.ignore_patterns(*DROPPED))
    shutil.rmtree(OUT / "skills/poteto-help/references")  # adapted in help/
    shutil.copytree(src / "docs/guide", OUT / "docs/guide")
    for path in [p for p in OUT.rglob("*.md") if p.is_file()]:
        in_guide = "docs/guide" in path.as_posix()  # Lauren's words stay as they are
        path.write_text((guide_links if in_guide else rewrite)(path.read_text()))
        if path.name == "SKILL.md":
            path.rename(path.with_name("GUIDE.md"))
    for name, target in REPLACED.items():
        path = OUT / name.replace("SKILL.md", "GUIDE.md")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"Replaced in this stack. Read `bt-stack/{target}` instead.\n")
    for page in (OUT / "docs/guide").glob("*.md"):
        link_dropped(page)
    print(f"imported {len(list(OUT.glob('skills/*')))} pstack skills. Now run check.py")


if __name__ == "__main__":
    main(Path(sys.argv[1])) if len(sys.argv) == 2 else sys.exit(__doc__)
