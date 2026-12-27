"""Run: python3 scripts/test_install.py"""
import contextlib, io, json, shutil, tempfile, unittest
from pathlib import Path

import install


class OpenCode(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.home)
        self.config = self.home / ".config/opencode/opencode.json"

    def install(self, before=None):
        if before is not None:
            self.config.parent.mkdir(parents=True, exist_ok=True)
            self.config.write_text(before)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            install.install(self.home)
        return out.getvalue()

    def rules(self):
        return json.loads(self.config.read_text())["permission"]["skill"]

    def test_leaves_no_config_behind_without_opencode(self):
        self.install()
        self.assertFalse(self.config.parent.exists())

    def test_hides_every_inner_skill_but_not_the_entry_point(self):
        self.config.parent.mkdir(parents=True)
        self.install()
        rules = self.rules()
        self.assertEqual(rules["how"], "deny")
        self.assertEqual(rules["principle-*"], "deny")
        self.assertNotIn("bt-stack", rules)

    def test_keeps_the_users_settings_and_choices(self):
        self.install('{"theme": "x", "permission": {"bash": "ask", "skill": {"*": "allow", "how": "allow"}}}')
        config = json.loads(self.config.read_text())
        self.assertEqual((config["theme"], config["permission"]["bash"]), ("x", "ask"))
        self.assertEqual(self.rules()["how"], "allow")
        self.assertEqual(self.rules()["why"], "deny")
        self.assertEqual(next(iter(self.rules())), "*")

    def test_expands_the_one_word_forms(self):
        self.install('{"permission": "ask"}')
        self.assertEqual(json.loads(self.config.read_text())["permission"]["*"], "ask")
        self.install('{"permission": {"skill": "ask"}}')
        self.assertEqual(self.rules()["*"], "ask")
        self.assertEqual(self.rules()["how"], "deny")

    def test_a_second_run_changes_nothing(self):
        self.install("{}")
        first = self.config.read_text()
        self.install()
        self.assertEqual(self.config.read_text(), first)

    def test_leaves_a_config_it_cannot_parse_and_says_so(self):
        commented = '{\n  // mine\n  "theme": "x"\n}'
        self.assertIn(str(self.config), self.install(commented))
        self.assertEqual(self.config.read_text(), commented)
        self.assertTrue((self.home / ".agents/skills/bt-stack").is_symlink())


if __name__ == "__main__":
    unittest.main()
