#!/usr/bin/env python3
"""Make every pstack skill typeable by name: /how in Claude Code, $how in Codex.

Each command is a small file that points at its guide, so guide edits need no rerun.
Rerun after adding, renaming or deleting a guide. `--remove` takes the commands out.
"""
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS, CLAUDE = Path.home() / ".agents/skills", Path.home() / ".claude/skills"
STACK = AGENTS / "bt-stack"
MARK = "<!-- made by bt-stack/scripts/link_commands.py -->"
# Names Lauren's pstack docs use for files that moved in this stack.
MOVED = {
    "poteto-mode": ("SKILL.md", "Same as bt-stack."),
    "setup-bt-stack": ("setup-bt-stack.md", "Choose the stack's models and reasoning budget."),
    "poteto-help": ("poteto-help.md", "Ask how to use BT stack or which skill fits."),
    "setup-pstack": ("setup-bt-stack.md", "Choose the stack's models and reasoning budget."),
    "unslop": ("style.md", "Clean AI tells out of prose."),
    "deslop": ("review.md", "Find what a diff can lose."),
    "no-comments": ("review.md", "Strip comments that do not earn their place. Use only the `comment:` and `silenced:` findings."),
}


def commands():
    """Yield name, guide path inside the stack, and frontmatter description line."""
    for name, (file, about) in MOVED.items():
        yield name, file, f'description: "{about}"'
    for guide in sorted((ROOT / "pstack/skills").glob("*/GUIDE.md")):
        name = guide.parent.name
        # Principles are steered by name in a prompt, and 24 more would bury the menu.
        if not name.startswith("principle-"):
            yield name, guide.relative_to(ROOT), re.search(r"^description: .+$", guide.read_text(), re.M)[0]


def body(name, file, description):
    skip = "" if file == "SKILL.md" else " Skip its routing table, because the user already picked."
    job = f" The job: {MOVED[name][1]}" if name in MOVED else ""
    return f"""---
name: {name}
{description}
disable-model-invocation: true
allowed-tools: Read(/{STACK}/**), Read(/{STACK.resolve()}/**)
---
{MARK}
1. If this chat has not loaded bt-stack yet, read `{STACK}/SKILL.md` and `{STACK}/style.md`.{skip}
2. Read `{STACK / file}` and run its steps on what the user typed after the name. When it says to start a subagent, the user is asking you for that subagent.{job}
"""


def ours(folder):
    if folder.is_symlink() and not folder.exists():
        return folder.readlink() == Path("../../.agents/skills") / folder.name
    skill = folder / "SKILL.md"
    return skill.is_file() and MARK in skill.read_text()


def remove():
    for root in (CLAUDE, AGENTS):
        for folder in list(root.glob("*")):
            if ours(folder):
                folder.unlink() if folder.is_symlink() else shutil.rmtree(folder)


def link():
    taken = []
    for name, file, description in commands():
        folder, alias = AGENTS / name, CLAUDE / name
        if any((p.exists() or p.is_symlink()) for p in (folder, alias)):
            taken.append(name)
            continue
        (folder / "agents").mkdir(parents=True)
        (folder / "SKILL.md").write_text(body(name, file, description))
        # Codex ignores disable-model-invocation. This keeps the description out of its context.
        (folder / "agents/openai.yaml").write_text("policy:\n  allow_implicit_invocation: false\n")
        alias.symlink_to(Path("../../.agents/skills") / name)
    return taken


if __name__ == "__main__":
    if not STACK.exists():
        sys.exit(f"{STACK} is missing. Link the stack first: pstack/docs/guide/01-setup.md")
    CLAUDE.mkdir(parents=True, exist_ok=True)
    remove()
    if "--remove" in sys.argv[1:]:
        sys.exit()
    if taken := link():
        sys.exit(f"Skipped, you already have a skill with this name: {', '.join(taken)}")
    print("ok")
