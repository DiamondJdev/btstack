import json, subprocess, tempfile

DATA = [{"title": "Pay rent", "due": "2026-01-01", "done": False}, {"title": "Café order", "due": "2026-02-01", "done": True}]


def run(data, *args):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(data, f)
    return subprocess.run([sys.executable, "-m", "tasks.cli", "--file", f.name, "--today", "2026-06-01", "report", *args],
                          capture_output=True, text=True).stdout


def rows(text):
    try:
        found = json.loads(text)
    except ValueError:
        return None
    return found if isinstance(found, list) else next((v for v in found.values() if isinstance(v, list)), None)


check("text is byte-identical", run(DATA) == "! 1 overdue\n[ ] Pay rent             2026-01-01\n[x] Café order           2026-02-01\n")
check("empty text is byte-identical", run([]) == "no tasks\n")
check("json parses with overdue tasks", rows(run(DATA, "--json")) is not None)
check("json keeps every task", [r.get("title") for r in rows(run(DATA, "--json")) or []] == ["Pay rent", "Café order"])
check("json with no tasks parses", rows(run([], "--json")) == [])
check("json respects --open", len(rows(run(DATA, "--open", "--json")) or []) == 1)
