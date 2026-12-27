"""Run: python3 scripts/test_install.py"""
import contextlib, io, json, os, shutil, tempfile, unittest
from pathlib import Path
from unittest import mock

import install


class OpenCode(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.home)
        self.config = self.home / ".config/opencode/opencode.json"
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("XDG_CONFIG_HOME", None)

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

    def test_warns_when_the_users_jsonc_sets_permissions_of_its_own(self):
        self.config.parent.mkdir(parents=True)
        theirs = self.config.with_suffix(".jsonc")
        theirs.write_text('{\n  // mine\n  "permission": "allow"\n}')
        self.assertIn(str(theirs), self.install())
        self.assertFalse(self.config.exists())

    def test_follows_xdg_config_home(self):
        self.config = self.home / "xdg/opencode/opencode.json"
        os.environ["XDG_CONFIG_HOME"] = str(self.home / "xdg")
        self.install("{}")
        self.assertEqual(self.rules()["how"], "deny")

    def test_leaves_the_users_own_skill_of_the_same_name_visible(self):
        for folder in (".config/opencode/skills/tdd", ".claude/skills/why"):
            (self.home / folder).mkdir(parents=True)
            (self.home / folder / "SKILL.md").write_text("mine")
        self.install("{}")
        self.assertNotIn("tdd", self.rules())
        self.assertNotIn("why", self.rules())
        self.assertEqual(self.rules()["how"], "deny")

    def test_puts_skill_rules_after_a_catch_all(self):
        self.install('{"permission": {"skill": {"how": "allow"}, "*": "allow"}}')
        self.assertEqual(list(json.loads(self.config.read_text())["permission"]), ["*", "skill"])

    def test_keeps_the_file_mode(self):
        self.install("{}")
        self.config.write_text("{}")
        self.config.chmod(0o644)
        self.install()
        self.assertEqual(self.config.stat().st_mode & 0o777, 0o644)


if __name__ == "__main__":
    unittest.main()
