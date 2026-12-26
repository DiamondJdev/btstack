"""Run: python3 scripts/test_link_commands.py"""
import os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("link_commands.py")
GUIDES = SCRIPT.parent.parent / "pstack/skills"


class LinkCommands(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.agents, self.claude = self.home / ".agents/skills", self.home / ".claude/skills"
        self.agents.mkdir(parents=True)
        (self.agents / "bt-stack").symlink_to(GUIDES.parent.parent)

    def run_script(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], env={**os.environ, "HOME": str(self.home)},
                              capture_output=True, text=True)

    def test_every_guide_but_principles_is_a_command_in_both_apps(self):
        self.assertEqual(self.run_script().returncode, 0)
        want = {p.parent.name for p in GUIDES.glob("*/GUIDE.md") if not p.parent.name.startswith("principle-")}
        self.assertLessEqual(want | {"poteto-mode", "unslop"}, {p.name for p in self.claude.iterdir()})
        self.assertFalse(list(self.agents.glob("principle-*")))
        text = (self.claude / "how/SKILL.md").read_text()
        self.assertIn("name: how\n", text)
        self.assertIn("disable-model-invocation: true", text)
        self.assertIn(str(self.agents / "bt-stack/pstack/skills/how/GUIDE.md"), text)
        self.assertIn("allow_implicit_invocation: false", (self.agents / "how/agents/openai.yaml").read_text())

    def test_second_run_changes_nothing(self):
        self.run_script()
        before = {p: p.read_text() for p in self.agents.glob("*/SKILL.md")}
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(before, {p: p.read_text() for p in self.agents.glob("*/SKILL.md")})

    def test_keeps_a_skill_the_user_already_has(self):
        for root in (self.agents, self.claude):
            (root / "teach").mkdir(parents=True)
            (root / "teach/SKILL.md").write_text("mine")
        out = self.run_script()
        self.assertEqual(out.returncode, 1)
        self.assertIn("teach", out.stderr)
        self.assertEqual((self.agents / "teach/SKILL.md").read_text(), "mine")
        self.assertEqual((self.claude / "teach/SKILL.md").read_text(), "mine")
        self.assertTrue((self.claude / "how/SKILL.md").exists())

    def test_moved_names_say_what_they_do(self):
        self.run_script()
        read = lambda name: (self.claude / name / "SKILL.md").read_text().split("---")[2]
        self.assertNotIn("routing table", read("poteto-mode"))
        self.assertIn("routing table", read("how"))
        self.assertNotEqual(read("deslop"), read("no-comments"))
        self.assertIn("`comment:`", read("no-comments"))
        self.assertTrue((self.claude / "setup-bt-stack").exists())

    def test_repairs_its_own_broken_link(self):
        self.run_script()
        shutil.rmtree(self.agents / "how")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertTrue((self.claude / "how/SKILL.md").exists())

    def test_remove_takes_out_only_what_it_made(self):
        (self.agents / "mine").mkdir()
        (self.agents / "mine/SKILL.md").write_text("mine")
        self.run_script()
        self.assertEqual(self.run_script("--remove").returncode, 0)
        self.assertEqual({p.name for p in self.agents.iterdir()}, {"bt-stack", "mine"})
        self.assertEqual(list(self.claude.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
