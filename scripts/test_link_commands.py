"""Run: python3 scripts/test_link_commands.py"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "<!-- made by bt-stack/scripts/link_commands.py -->"


class LinkCommands(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home, self.stack = Path(tmp.name) / "home", Path(tmp.name) / "stack"
        for part in ("scripts", "plugin", "pstack/skills"):
            shutil.copytree(ROOT / part, self.stack / part, ignore=shutil.ignore_patterns("node_modules", "__pycache__"))
        self.agents, self.claude = self.home / ".agents/skills", self.home / ".claude/skills"
        self.agents.mkdir(parents=True)
        self.claude.mkdir(parents=True)
        (self.agents / "bt-stack").symlink_to(self.stack)
        self.plugin = self.claude / "bt-stack-commands"

    def run_script(self, *args):
        return subprocess.run([sys.executable, self.stack / "scripts/link_commands.py", *args],
                              env={**os.environ, "HOME": str(self.home)}, capture_output=True, text=True)

    def skill(self, name):
        return (self.plugin / "skills" / name / "SKILL.md").read_text()

    def old_command(self, name):
        (self.agents / name).mkdir()
        (self.agents / name / "SKILL.md").write_text(f"{MARK}\nold")
        (self.claude / name).symlink_to(Path("../../.agents/skills") / name)

    def test_claude_finds_a_plugin_named_bt_stack(self):
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(json.loads((self.plugin / ".claude-plugin/plugin.json").read_text())["name"], "bt-stack")

    def test_every_guide_but_principles_is_a_command(self):
        self.run_script()
        want = {p.parent.name for p in (self.stack / "pstack/skills").glob("*/GUIDE.md") if not p.parent.name.startswith("principle-")}
        made = {p.name for p in (self.plugin / "skills").iterdir()}
        self.assertLessEqual(want | {"poteto-mode", "unslop"}, made)
        self.assertFalse([n for n in made if n.startswith("principle-")])
        self.assertIn("name: how\n", self.skill("how"))
        self.assertIn("disable-model-invocation: true", self.skill("how"))
        self.assertIn("~/.agents/skills/bt-stack/pstack/skills/how/GUIDE.md", self.skill("how"))
        self.assertIn("allow_implicit_invocation: false", (self.plugin / "skills/how/agents/openai.yaml").read_text())

    def test_claude_may_read_the_link_and_the_real_folder(self):
        self.run_script()
        rule = f"allowed-tools: Read(~/.agents/skills/bt-stack/**), Read(/{self.stack.resolve()}/**)\n"
        self.assertIn(rule, self.skill("how"))

    def test_moved_names_say_what_they_do(self):
        self.run_script()
        read = lambda name: self.skill(name).split("---")[2]
        self.assertNotIn("routing table", read("poteto-mode"))
        self.assertIn("routing table", read("how"))
        self.assertNotEqual(read("deslop"), read("no-comments"))
        self.assertIn("`comment:`", read("no-comments"))

    def test_deleted_guide_loses_its_command(self):
        self.run_script()
        shutil.rmtree(self.stack / "pstack/skills/how")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertFalse((self.plugin / "skills/how").exists())

    def test_replaces_the_old_short_commands_and_nothing_else(self):
        self.old_command("how")
        (self.agents / "teach").mkdir()
        (self.agents / "teach/SKILL.md").write_text("mine")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual({p.name for p in self.agents.iterdir()}, {"bt-stack", "teach"})
        self.assertEqual({p.name for p in self.claude.iterdir()}, {"bt-stack-commands"})

    def test_keeps_a_folder_of_yours_with_the_plugin_name(self):
        self.plugin.mkdir()
        out = self.run_script()
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("bt-stack-commands", out.stderr)
        self.assertFalse(self.plugin.is_symlink())

    def test_second_run_then_remove(self):
        self.run_script()
        self.assertEqual(self.run_script().returncode, 0)
        self.old_command("how")
        self.assertEqual(self.run_script("--remove").returncode, 0)
        self.assertEqual(list(self.claude.iterdir()), [])
        self.assertTrue((self.stack / "plugin/skills/how/SKILL.md").exists())

    def stale(self):
        code = "import link_commands; print(*link_commands.stale())"
        return subprocess.run([sys.executable, "-c", code], cwd=self.stack / "scripts", env={**os.environ, "HOME": str(self.home)},
                              capture_output=True, text=True, check=True).stdout

    def test_spots_commands_that_are_out_of_date(self):
        self.run_script()
        (self.stack / "plugin/skills/.DS_Store").write_bytes(b"\xff\x00")
        self.assertEqual(self.stale().strip(), "")
        guide = self.stack / "pstack/skills/how/GUIDE.md"
        guide.write_text(guide.read_text().replace("description: ", "description: New. ", 1))
        shutil.rmtree(self.stack / "pstack/skills/teach")
        self.assertIn("plugin/skills/how/SKILL.md", self.stale())
        self.assertIn("plugin/skills/teach/SKILL.md", self.stale())

    def test_keeps_skills_you_wrote_in_the_plugin(self):
        extra, same_name = (self.stack / f"plugin/skills/{n}/SKILL.md" for n in ("mine", "how"))
        extra.parent.mkdir()
        for skill in (extra, same_name):
            skill.write_text("mine")
        out = self.run_script()
        self.assertEqual((extra.read_text(), same_name.read_text()), ("mine", "mine"))
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("how", out.stderr)
        self.assertTrue((self.plugin / "skills/why/SKILL.md").exists())

    def test_keeps_your_own_link_with_the_plugin_name(self):
        self.plugin.symlink_to(self.home)
        for args in ([], ["--remove"]):
            self.assertNotEqual(self.run_script(*args).returncode, 0)
            self.assertEqual(self.plugin.resolve(), self.home.resolve())

    def test_a_bad_guide_leaves_the_working_plugin_alone(self):
        self.run_script()
        (self.stack / "pstack/skills/broken").mkdir()
        (self.stack / "pstack/skills/broken/GUIDE.md").write_text("no description")
        out = self.run_script()
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("broken", out.stderr)
        self.assertTrue((self.plugin / "skills/how/SKILL.md").exists())

    def test_a_second_checkout_writes_its_files_but_links_nothing(self):
        (self.agents / "bt-stack").unlink()
        (self.agents / "bt-stack").symlink_to(self.home)
        self.old_command("how")
        shutil.rmtree(self.stack / "plugin/skills")
        out = self.run_script()
        self.assertIn("not linked", out.stdout)
        self.assertTrue((self.stack / "plugin/skills/how/SKILL.md").exists())
        self.assertTrue((self.claude / "how/SKILL.md").exists())
        self.assertFalse(self.plugin.is_symlink())

    def test_files_from_another_folder_are_not_out_of_date(self):
        self.run_script()
        (self.agents / "bt-stack").unlink()
        (self.agents / "bt-stack").symlink_to(self.home)
        self.assertEqual(self.stale().strip(), "")


if __name__ == "__main__":
    unittest.main()
