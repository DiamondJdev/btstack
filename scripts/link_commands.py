#!/usr/bin/env python3
"""Make every pstack skill typeable: /bt-stack:how in Claude Code, $bt-stack:how in Codex.

Writes one small file per skill into plugin/skills, pointing at its guide, then links plugin/
into Claude Code. Codex finds it through its bt-stack link. Rerun after adding, renaming or
deleting a guide, or changing its description.

`--remove` takes the link out of Claude Code.
"""
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugin/skills"
AGENTS, CLAUDE = Path.home() / ".agents/skills", Path.home() / ".claude/skills"
# Claude Code takes the plugin's name from plugin.json. The link needs its own name because
# the bt-stack link beside it is the main skill.
LINK, TARGET = CLAUDE / "bt-stack-commands", Path("../../.agents/skills/bt-stack/plugin")
STACK = "~/.agents/skills/bt-stack"
MARK = "<!-- made by bt-stack/scripts/link_commands.py -->"


def real_stack():
    """Where the link leads. Claude Code asks permission for this path as well as the link."""
    real = (AGENTS / "bt-stack").resolve()
    home = Path.home().resolve()
    return f"~/{real.relative_to(home)}" if real.is_relative_to(home) else f"/{real}"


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
            description = re.search(r"^description: .+$", guide.read_text(), re.M)
            if not description:
                sys.exit(f"{guide.relative_to(ROOT)} has no description line. Nothing was changed.")
            yield name, guide.relative_to(ROOT), description[0]


def body(name, file, description):
    skip = "" if file == "SKILL.md" else " Skip its routing table, because the user already picked."
    job = f" The job: {MOVED[name][1]}" if name in MOVED else ""
    return f"""---
name: {name}
{description}
disable-model-invocation: true
allowed-tools: Read({STACK}/**), Read({real_stack()}/**)
---
{MARK}
1. If this chat has not loaded bt-stack yet, read `{STACK}/SKILL.md` and `{STACK}/style.md`.{skip}
2. Read `{STACK}/{file}` and run its steps on what the user typed after the name. When it says to start a subagent, the user is asking you for that subagent.{job}
"""


def files():
    """Every generated file: path to text."""
    made = {}
    for name, file, description in commands():
        made[SKILLS / name / "SKILL.md"] = body(name, file, description)
        # Codex ignores disable-model-invocation. This keeps the description out of its context.
        made[SKILLS / name / "agents/openai.yaml"] = "policy:\n  allow_implicit_invocation: false\n"
    return made


def ours(root):
    """Skill folders under root that this script made."""
    return [p.parent for p in root.glob("*/SKILL.md") if MARK.encode() in p.read_bytes()]


def stale():
    """Generated files that are missing, changed or left over."""
    # The real folder's path differs between computers, so that line may differ too.
    same = lambda text: re.sub(r"^allowed-tools: .*$", "", text, flags=re.M)
    want = files()
    wrong = {p for p, text in want.items() if not p.exists() or same(p.read_text()) != same(text)}
    left_over = {folder / "SKILL.md" for folder in ours(SKILLS)} - want.keys()
    return sorted(str(p.relative_to(ROOT)) for p in wrong | left_over)


def clear(root):
    for folder in ours(root):
        folder.unlink() if folder.is_symlink() else shutil.rmtree(folder)


def write():
    """Rewrite plugin/skills. Returns the names skipped because the user wrote that skill."""
    made = files()  # Built first, so a bad guide stops the run before anything is deleted.
    clear(SKILLS)
    taken = {folder.parent.name for folder in SKILLS.glob("*/SKILL.md")}
    for path, text in made.items():
        if path.relative_to(SKILLS).parts[0] not in taken:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    return sorted(taken & {path.relative_to(SKILLS).parts[0] for path in made})


def main(args):
    stack = AGENTS / "bt-stack"
    if not stack.exists():
        return f"{stack} is missing. Link the stack first: pstack/docs/guide/01-setup.md"
    if (LINK.exists() or LINK.is_symlink()) and not (LINK.is_symlink() and LINK.readlink() == TARGET):
        return f"{LINK} is not from this script. Move it, then run this again."
    remove, linked = "--remove" in args, stack.resolve() == ROOT
    taken = [] if remove else write()
    if remove or linked:
        # An earlier version of this script made /how and the rest as loose skills.
        clear(CLAUDE)
        clear(AGENTS)
        LINK.unlink(missing_ok=True)
    if linked and not remove:
        CLAUDE.mkdir(parents=True, exist_ok=True)
        LINK.symlink_to(TARGET)
    if taken:
        return f"Skipped, you wrote a skill with this name in plugin/skills: {', '.join(taken)}"
    print("ok" if remove or linked else f"Wrote plugin/skills here, not linked: {stack} is another copy.")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
