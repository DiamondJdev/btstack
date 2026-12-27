#!/usr/bin/env python3
"""Link the stack, set up Claude Code and OpenCode, and archive legacy commands."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile, mkdtemp

ROOT = Path(__file__).resolve().parents[1]
LEGACY_MARKER = b"<!-- made by bt-stack/scripts/link_commands.py -->"


def save_json(path, data):
    with NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as temporary:
        json.dump(data, temporary, indent=2)
        temporary.write("\n")
    if path.exists():
        Path(temporary.name).chmod(path.stat().st_mode & 0o777)
    Path(temporary.name).replace(path)


def hide_inner_skills(home):
    """OpenCode 1.x ignores disable-model-invocation, so every chat would pay for every description."""
    folder = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "opencode"
    if not folder.is_dir():
        return
    path = (folder / "opencode.json").resolve()
    # OpenCode merges this file over opencode.json, so its permissions could undo ours.
    commented = folder / "opencode.jsonc"
    if commented.exists() and '"permission"' in commented.read_text():
        print(f"{commented} sets its own permissions, so OpenCode will list every inner skill in each chat.")
        return

    def rules(value):
        return {"*": value} if isinstance(value, str) else dict(value or {})

    try:
        config = json.loads(path.read_text()) if path.exists() else {}
        permission = rules(config.get("permission"))
        skill = rules(permission.get("skill"))
    except (AttributeError, TypeError, ValueError):
        print(f"Could not read {path} as plain JSON, so OpenCode will list every inner skill in each chat.")
        return
    own = [folder / "skills", folder / "skill", home / ".claude/skills", home / ".agents/skills"]
    names = sorted(
        page.parent.name
        for page in ROOT.glob("plugin/skills/*/SKILL.md")
        if not any((skills / page.parent.name / "SKILL.md").exists() for skills in own)
    )
    hidden = ["principle-*", *(name for name in names if not name.startswith("principle-"))]
    # OpenCode applies the last rule that matches, so these go after any "*", at both levels.
    wanted = {**skill, **{name: "deny" for name in hidden if name not in skill}}
    if wanted != skill:
        others = {key: value for key, value in permission.items() if key != "skill"}
        save_json(path, {**config, "permission": {**others, "skill": wanted}})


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

    if legacy:
        backup = Path(mkdtemp(prefix=".bt-stack-legacy-", dir=home))
        for entry in legacy:
            destination = backup / entry.relative_to(home)
            destination.parent.mkdir(parents=True, exist_ok=True)
            entry.rename(destination)
        print(f"Archived {len(legacy)} legacy entries in {backup}")

    # After the archive, so an old generated /how does not count as the user's own skill.
    hide_inner_skills(home)

    print("BT stack is linked for Claude Code, Codex, OpenCode and Freebuff. Start a new chat.")


if __name__ == "__main__":
    install(Path.home().resolve())
