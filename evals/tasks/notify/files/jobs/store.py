import json
from pathlib import Path


class Store:
    """Job state on disk. Several workers restart and share it, one at a time."""

    def __init__(self, path):
        self.path = Path(path)

    def _read(self):
        return json.loads(self.path.read_text()) if self.path.exists() else {}

    def add(self, job_id, user, text):
        jobs = self._read()
        jobs[job_id] = {"user": user, "text": text, "status": "pending"}
        self._write(jobs)

    def pending(self):
        return [(i, j) for i, j in self._read().items() if j["status"] == "pending"]

    def mark_done(self, job_id):
        jobs = self._read()
        jobs[job_id]["status"] = "done"
        self._write(jobs)

    def _write(self, jobs):
        self.path.write_text(json.dumps(jobs))
