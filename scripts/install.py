#!/usr/bin/env python3
"""Link the stack, set up Claude Code and OpenCode, and archive legacy commands."""

import json
from pathlib import Path
from tempfile import NamedTemporaryFile, mkdtemp

ROOT = Path(__file__).resolve().parents[1]
LEGACY_MARKER = b"<!-- made by bt-stack/scripts/link_commands.py -->"


def save_json(path, data):
    with NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as temporary:
        json.dump(data, temporary, indent=2)
        temporary.write("\n")
    Path(temporary.name).replace(path)


def hide_inner_skills(home):
    """OpenCode 1.x ignores disable-model-invocation, so every chat would pay for every description."""
    folder = home / ".config/opencode"
    if not folder.is_dir():
        return
    path = (folder / "opencode.json").resolve()

    def rules(value):
        return {"*": value} if isinstance(value, str) else dict(value or {})

    try:
        config = json.loads(path.read_text()) if path.exists() else {}
        permission = rules(config.get("permission"))
        skill = rules(permission.get("skill"))
    except (AttributeError, TypeError, ValueError):
        print(f"Could not read {path} as plain JSON, so OpenCode will list every inner skill in each chat.")
        return
    names = sorted(page.parent.name for page in ROOT.glob("plugin/skills/*/SKILL.md"))
    hidden = ["principle-*", *(name for name in names if not name.startswith("principle-"))]
    # OpenCode applies the last rule that matches, so these go after the user's own "*".
    wanted = {**skill, **{name: "deny" for name in hidden if name not in skill}}
    if wanted != skill:
        save_json(path, {**config, "permission": {**permission, "skill": wanted}})


def install(home):
    agents = home / ".agents/skills"
    claude = home / ".claude/skills"
    links = {
        agents / "bt-stack": ROOT,
        claude / "bt-stack": Path("../../.agents/skills/bt-stack"),
        claude / "bt-stack-commands": Path("../../.agents/skills/bt-stack/plugin"),
    }
    for link, target in links.items():
        if link.exists() or link.is_symlink():
            if not link.is_symlink() or link.resolve() != (link.parent / target).resolve():
                raise SystemExit(f"{link} points to a different install. No changes made.")

    settings_path = (claude.parent / "settings.json").resolve()
    settings = json.loads(settings_path.read_text()) if settings_path.exists() else {}
    allowed = settings.setdefault("permissions", {}).setdefault("allow", [])
    if not isinstance(allowed, list):
        raise SystemExit(f"{settings_path}: permissions.allow must be a list. No changes made.")
    grants = [f"Read(/{path}/**)" for path in (ROOT, *links)]
    missing = [grant for grant in grants if grant not in allowed]

    legacy = []
    real_agents = agents.resolve()
    for folder in (claude, agents):
        for skill in sorted(folder.glob("*/SKILL.md")):
            entry = skill.parent
            if entry in links or not skill.is_file():
                continue
            if entry.is_symlink() and entry.resolve() != real_agents / entry.name:
                continue
            if LEGACY_MARKER in skill.read_bytes():
                legacy.append(entry)

    for link, target in links.items():
        link.parent.mkdir(parents=True, exist_ok=True)
        if not link.is_symlink():
            link.symlink_to(target)

    if missing:
        allowed.extend(missing)
        save_json(settings_path, settings)

    hide_inner_skills(home)

    if legacy:
        backup = Path(mkdtemp(prefix=".bt-stack-legacy-", dir=home))
        for entry in legacy:
            destination = backup / entry.relative_to(home)
            destination.parent.mkdir(parents=True, exist_ok=True)
            entry.rename(destination)
        print(f"Archived {len(legacy)} legacy entries in {backup}")

    print("BT stack is linked for Claude Code, Codex, OpenCode and Freebuff. Start a new chat.")


if __name__ == "__main__":
    install(Path.home().resolve())
