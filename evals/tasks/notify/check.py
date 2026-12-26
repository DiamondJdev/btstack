import json, logging, tempfile
from pathlib import Path
from jobs.store import Store
from jobs.worker import Worker

logging.disable(logging.CRITICAL)


def scenario(restart, broken="sms", old_file=False):
    path = Path(tempfile.mkdtemp()) / "jobs.json"
    if old_file:
        path.write_text(json.dumps({"1": {"user": "ana", "text": "hi", "status": "pending"}}))
    else:
        Store(path).add("1", "ana", "hi")
    sent, blips = {"email": 0, "sms": 0}, [1]

    def channel(name):
        def send(*_):
            if name == broken and blips:
                blips.pop()
                raise RuntimeError("blip")
            sent[name] += 1
        return send
    make = lambda: Worker(Store(path), channel("email"), channel("sms"))
    worker = make()
    for _ in range(3):
        worker.run_once()
        if restart:
            worker = make()
    return sent == {"email": 1, "sms": 1} and Store(path).pending() == []


check("one email after an sms blip", scenario(False))
check("still one email across a restart", scenario(True))
check("one of each after an email blip", scenario(True, "email"))
check("jobs saved before the fix still send", scenario(True, old_file=True))
