---
name: benchmark-checklist
description: "Vet a perf measurement (limiter, tuning, limits, errors, repeatability, relevance, and whether the work happened) before you report or act on it. Use when you run a benchmark or report a speedup or regression you measured."
disable-model-invocation: true
allowed-tools: Read(~/.agents/skills/bt-stack/**), Read(~/Documents/bt-stack/**)
---
<!-- made by bt-stack/scripts/link_commands.py -->
1. If this chat has not loaded bt-stack yet, read `~/.agents/skills/bt-stack/SKILL.md` and `~/.agents/skills/bt-stack/style.md`. Skip its routing table, because the user already picked.
2. Read `~/.agents/skills/bt-stack/pstack/skills/benchmark-checklist/GUIDE.md` and run its steps on what the user typed after the name. When it says to start a subagent, the user is asking you for that subagent.
