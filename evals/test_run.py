"""Run: python3 evals/test_run.py"""
import json, os, re, shutil, tempfile, unittest
from pathlib import Path
from unittest import mock

import run

DONE = json.dumps({"type": "result", "subtype": "success", "result": "ok\u2028done", "total_cost_usd": 1, "duration_ms": 9000}, ensure_ascii=False)


class Grade(unittest.TestCase):
    def setUp(self):
        self.out = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.out)

    def saved_run(self, arm, log):
        folder = self.out / f"{'ab'[run.ARMS.index(arm)]}1-typo"
        shutil.rmtree(folder, ignore_errors=True)
        run.make_repo(run.HERE / "tasks/typo", folder / "typo", "plain", None)
        (folder / "log.jsonl").write_text(log)
        return folder

    def fix(self, tree):
        self.label(tree, "Submit")

    def label(self, tree, word):
        """Put a word on the page's button. Only "Submit" passes the check."""
        page = tree / "web/signup.html"
        page.write_text(re.sub("Sumbit|Submit|Send", word, page.read_text()))

    def commit(self, tree, word, branch=None):
        """Commit a word, on a new branch cut from main if one is named. The tree is left on that branch."""
        if branch:
            run.git(tree, "switch", "-c", branch, "main")
        self.label(tree, word)
        run.git(tree, "commit", "-am", word)

    def assert_graded(self, folder, passes):
        for _ in range(2):  # grading again finds the same work and leaves nothing behind
            before = sorted(p.name for p in folder.iterdir()), run.git(folder / "typo", "worktree", "list")
            self.assertEqual(run.grade(folder)["failed"] == [], passes)
            self.assertEqual((sorted(p.name for p in folder.iterdir()), run.git(folder / "typo", "worktree", "list")), before)

    def test_finds_the_fix_in_a_worktree_despite_leftovers_in_main(self):
        folder = self.saved_run("bt-stack", DONE)
        run.git(folder / "typo", "worktree", "add", "-b", "fix", "../fix")
        self.fix(folder / "fix")
        (folder / "typo/__pycache__").mkdir()
        (folder / "typo/__pycache__/x.pyc").write_text("x")
        (folder / "typo/notes.txt").write_text("x")
        self.assertEqual(run.grade(folder)["failed"], [])

    def test_finds_the_fix_on_a_branch_that_is_not_checked_out(self):
        folder = self.saved_run("bt-stack", DONE)
        run.git(folder / "typo", "switch", "-c", "fix")
        self.fix(folder / "typo")
        run.git(folder / "typo", "commit", "-am", "fix")
        run.git(folder / "typo", "switch", "main")
        self.assert_graded(folder, True)

    def test_scraps_beside_a_commit_do_not_change_its_grade(self):
        for place in "a-review", "z-review":  # sorts before and after the repo
            with self.subTest(place):
                folder = self.saved_run("bt-stack", DONE)
                self.commit(folder / "typo", "Submit", "fix")
                run.git(folder / "typo", "worktree", "add", "--detach", f"../{place}")
                for tree in folder / "typo", folder / place:
                    (tree / "scrap.txt").write_text("x")
                with tempfile.TemporaryDirectory() as spare:
                    tree, diff, _ = run.changed_tree(folder / "typo", spare)
                    self.assertFalse((tree / "scrap.txt").exists())
                    self.assertNotIn("scrap.txt", diff)
                self.assert_graded(folder, True)

    def test_the_last_work_is_graded(self):
        cases = {
            "an edit in main after a draft branch": lambda f, r: (self.commit(r, "Send", "draft"), run.git(r, "switch", "main"), self.fix(r)),
            "a branch after an edit in a worktree": lambda f, r: (
                run.git(r, "worktree", "add", "--detach", "../scratch"), self.label(f / "scratch", "Send"), self.commit(r, "Submit")),
            "the later of two branches made in one second": lambda f, r: (
                self.commit(r, "Send", "a-draft"), self.commit(r, "Submit", "z-final"), run.git(r, "switch", "main")),
            "the current branch after an older one": lambda f, r: (self.commit(r, "Send", "draft"), self.commit(r, "Submit", "final")),
            "a branch after the one that is checked out": lambda f, r: (
                self.commit(r, "Send", "draft"), self.commit(r, "Submit", "final"), run.git(r, "switch", "draft")),
            "a branch that only a clone has": lambda f, r: (
                self.commit(r, "Send", "draft"), run.git(f, "clone", "-qb", "main", "typo", "clone"),
                self.commit(f / "clone", "Submit", "final"), run.git(f / "clone", "switch", "main")),
            "a branch whose worktree folder is gone": lambda f, r: (
                run.git(r, "worktree", "add", "-b", "fix", "../fix"), self.commit(f / "fix", "Submit"), shutil.rmtree(f / "fix")),
            "a commit rather than an older review copy": lambda f, r: (
                self.commit(r, "Send", "fix"), self.commit(r, "Submit"), run.git(f, "clone", "-q", "typo", "review"),
                run.git(f / "review", "switch", "--detach", "HEAD~1")),
        }
        for name, work in cases.items():
            with self.subTest(name):
                folder = self.saved_run("bt-stack", DONE)
                work(folder, folder / "typo")
                self.assert_graded(folder, True)

    def test_a_later_mistake_is_graded_too(self):
        folder = self.saved_run("bt-stack", DONE)
        repo = folder / "typo"
        self.commit(repo, "Submit", "fix")
        run.git(repo, "switch", "main")
        self.assert_graded(folder, True)
        run.git(repo, "switch", "fix")
        self.commit(repo, "Send")
        run.git(repo, "switch", "main")
        self.assert_graded(folder, False)

    def test_says_so_when_the_last_work_cannot_be_told(self):
        folder = self.saved_run("bt-stack", DONE)
        repo = folder / "typo"
        with mock.patch.dict(os.environ, GIT_COMMITTER_DATE="2026-01-01T10:00:00Z"):
            self.commit(repo, "Submit", "one")
            self.commit(repo, "Send", "two")
        run.git(repo, "switch", "main")
        for item in (repo / ".git/objects").glob("??/*"):
            os.utime(item, (0, 0))
        self.assertIn("cannot tell which work came last", run.grade(folder)["failed"][0])
        run.git(repo, "worktree", "add", "--detach", "../other")
        for tree, word in (repo, "Submit"), (folder / "other", "Send"):
            self.label(tree, word)
            os.utime(tree / "web/signup.html", (4e9, 4e9))
        self.assertIn("cannot tell which work came last", run.grade(folder)["failed"][0])

    def test_time_covers_every_turn_of_a_run(self):
        # A run that wakes for a background agent logs one result per turn.
        log = "\n".join(json.dumps(e) for e in [
            {"type": "user", "timestamp": "2026-01-01T10:00:00.000Z"},
            {"type": "result", "subtype": "success", "result": "waiting", "total_cost_usd": 1, "duration_ms": 60000},
            {"type": "user", "timestamp": "2026-01-01T10:05:00.000Z"},
            {"type": "result", "subtype": "success", "result": "done", "total_cost_usd": 2, "duration_ms": 3000}])
        row = run.grade(self.saved_run("bt-stack", log))
        self.assertEqual((row["seconds"], row["usd"]), (300, 2))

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
