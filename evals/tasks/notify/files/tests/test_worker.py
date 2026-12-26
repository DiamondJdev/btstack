import tempfile
import unittest
from pathlib import Path

from jobs.store import Store
from jobs.worker import Worker


class WorkerTest(unittest.TestCase):
    def test_sends_both(self):
        store = Store(Path(tempfile.mkdtemp()) / "jobs.json")
        store.add("1", "ana", "hi")
        sent = []
        Worker(store, lambda *a: sent.append("email"), lambda *a: sent.append("sms")).run_once()
        self.assertEqual(sent, ["email", "sms"])
        self.assertEqual(store.pending(), [])
