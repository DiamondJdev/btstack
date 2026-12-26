import io
import unittest
from contextlib import redirect_stdout

from tasks.cli import main


class Report(unittest.TestCase):
    def test_open(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main(["--today", "2025-12-01", "report", "--open"])
        self.assertEqual(out.getvalue(), "[ ] Pay rent             2026-01-01\n")
