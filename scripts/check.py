#!/usr/bin/env python3
"""Fail if the stack points at a file that is not there, or a skill would not load the way it should."""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAYBOOKS = ROOT / "plugin/playbooks"
errors = []

SKILLS = ROOT / "plugin/skills"
extra = [p for p in ROOT.rglob("SKILL.md") if p != ROOT / "SKILL.md" and p.parent.parent != SKILLS]
errors += [f"SKILL.md outside plugin/skills: {p.relative_to(ROOT)}" for p in extra]
skills = sorted(SKILLS.glob("*/SKILL.md"))
errors += [f"no SKILL.md: {d.relative_to(ROOT)}" for d in SKILLS.iterdir() if d.is_dir() and not (d / "SKILL.md").exists()]
for page in skills:
    head = page.read_text().split("---")[1]
    for line in (f"name: {page.parent.name}\n", "description: ", "disable-model-invocation: true"):
        if line not in head:
            errors.append(f"{page.relative_to(ROOT)}: frontmatter needs {line.strip()}")
    # Codex ignores disable-model-invocation. Without this file every chat pays for the description.
    yaml = page.parent / "agents/openai.yaml"
    if not yaml.exists() or "allow_implicit_invocation: false" not in yaml.read_text():
        errors.append(f"{yaml.relative_to(ROOT)}: needs allow_implicit_invocation: false")

own = [p for d in ("", "tools", "help") for p in (ROOT / d).glob("*.md")]
for page in own:
    for ref in re.findall(r"`((?:plugin|tools|scripts|licenses)/[^`\s<>*]+|[a-z-]+\.md)`", page.read_text()):
        if not any((base / ref).exists() for base in (ROOT, PLAYBOOKS)):
            errors.append(f"{page.name}: missing {ref}")
STACK_PATH = r"(?:\.\./|(?:plugin|skills|playbooks|references|scripts|tools|help|licenses)/)[^<>*]+"
for page in [*SKILLS.rglob("*.md"), *PLAYBOOKS.rglob("*.md")]:
    if "node_modules" in page.parts:
        continue
    # A skill may point into its own folder. Playbook paths start at the stack root.
    # Skills also name files they write, such as report.md, so bare names count in playbooks only.
    in_skill = page.is_relative_to(SKILLS)
    bases = [ROOT, SKILLS / page.relative_to(SKILLS).parts[0]] if in_skill else [ROOT]
    path = STACK_PATH if in_skill else STACK_PATH + r"|[a-z-]+\.md"
    for ref in [word for span in re.findall(r"`([^`\n]+)`", page.read_text()) for word in span.split()]:
        if re.fullmatch(path, ref) and not any((base / ref).exists() for base in bases):
            errors.append(f"{page.relative_to(ROOT)}: missing {ref}")
    # Other links here are examples that point into the reader's project.
    for ref in re.findall(r"\]\((\.\./[^)#\s]+)", page.read_text()):
        if not (page.parent / ref).exists():
            errors.append(f"{page.relative_to(ROOT)}: broken link {ref}")
guide = list((ROOT / "plugin/docs/guide").glob("*.md"))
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
# A name alone does not tell an agent when a principle applies.
code = (ROOT / "code.md").read_text()
for folder in (SKILLS).glob("principle-*"):
    if not re.search(rf"^- `{folder.name.removeprefix('principle-')}`: \S", code, re.M):
        errors.append(f"code.md: does not say when {folder.name} applies")
# The docs site builds its reference pages from these files, and shows people nothing else by default.
names = {page.parent.name for page in skills}
principles = {n.removeprefix("principle-") for n in names if n.startswith("principle-")}
for file, want in {
    "skills": {n for n in names if not n.startswith("principle-")},
    "principles": principles,
    "playbooks": {p.stem for p in PLAYBOOKS.glob("*.md")},
}.items():
    entries = dict(re.findall(r"^## (.+)\n([\s\S]*?)(?=^## |\Z)", (ROOT / f"help/{file}.md").read_text(), re.M))
    errors += [f"help/{file}.md: no entry for {n}" for n in sorted(want - entries.keys())]
    errors += [f"help/{file}.md: {n} does not exist" for n in sorted(entries.keys() - want)]
    errors += [f"help/{file}.md: {n} needs a description, a 'Use it when:' list and a prompt" for n, body in entries.items()
               if not re.fullmatch(r"\n\S.*\n\nUse it when:\n\n(?:- .+\n)+\n(?:```text\n[^`]+```\n+)+", body)]

# This stack does not run in Cursor.
cursor = re.compile(r"\bCursor\b|\.cursor\b|cursor-|\.mdc\b|\bAskQuestion|generalPurpose|agent-transcripts|[Gg]emini|[Gg]rok|"
                    r"claude-(?:opus|fable|sonnet|haiku)-\d[\d-]*-(?:low|medium|high|xhigh|max|fast)\b|[Bb]ugbot|\borigin pr\b|Origin's|app table|apps\.md|run_in_background|"
                    r"cloud_base_branch|cloud agent|update_state|Custom Mode|create-skill\b|comment-sicko|\*\*poteto-mode\*\*")
skip = {ROOT / "README.md", ROOT / "scripts/check.py"}
for page in [p for ext in ("md", "sh", "ts", "json", "toml") for p in ROOT.rglob(f"*.{ext}")]:
    if page in skip or page.is_relative_to(ROOT / "docs/blogs") or "node_modules" in page.parts or "licenses" in page.parts or page.is_relative_to(ROOT / "site/dist"):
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
