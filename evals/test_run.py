"""Run: python3 evals/test_run.py"""
import json, shutil, tempfile, unittest
from pathlib import Path

import run

DONE = json.dumps({"type": "result", "subtype": "success", "result": "ok\u2028done", "total_cost_usd": 1, "duration_ms": 9000}, ensure_ascii=False)


class Grade(unittest.TestCase):
    def setUp(self):
        self.out = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.out)

    def saved_run(self, arm, log):
        folder = self.out / f"{'ab'[run.ARMS.index(arm)]}1-typo"
        run.make_repo(run.HERE / "tasks/typo", folder / "typo", "plain", None)
        (folder / "log.jsonl").write_text(log)
        return folder

    def fix(self, tree):
        page = tree / "web/signup.html"
        page.write_text(page.read_text().replace("Sumbit", "Submit"))

    def test_finds_the_fix_in_a_worktree_despite_leftovers_in_main(self):
        folder = self.saved_run("bt-stack", DONE)
        run.git(folder / "typo", "worktree", "add", "-b", "fix", "../fix")
        self.fix(folder / "fix")
        (folder / "typo/__pycache__").mkdir()
        (folder / "typo/__pycache__/x.pyc").write_text("x")
        (folder / "typo/notes.txt").write_text("x")
        self.assertEqual(run.grade(folder)["failed"], [])

    def test_untouched_repo_fails(self):
        self.assertIn("typo fixed", run.grade(self.saved_run("plain", DONE))["failed"])

    def test_cut_off_log_is_a_timeout_with_unknown_cost(self):
        row = run.grade(self.saved_run("plain", DONE[:40]))
        self.assertIn("run ended: timeout", row["failed"])
        self.assertIsNone(row["usd"])
        run.table([row])

    def test_one_crash_does_not_lose_the_table(self):
        self.assertIn("no-such-task", run.safely(run.grade, self.out / "a1-no-such-task")["task"])


if __name__ == "__main__":
    unittest.main()
