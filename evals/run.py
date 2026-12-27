#!/usr/bin/env python3
"""Same prompts, with and without BT stack. Graded by code, not by a model.

  python3 evals/run.py --runs 3 --model opus            every task
  python3 evals/run.py --only refund --runs 1           one quick run
  python3 evals/run.py --regrade <folder>               grade saved runs again, for free

Each run gets its own throwaway repo, none of your personal settings, and no hint that
it is a test. Uses your Claude plan. Raw logs and results.jsonl land in the folder it prints.
"""
import argparse, json, re, shutil, statistics, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
STACK = HERE.parent
RULES = [HERE / "auto-load-rule.md", Path.home() / ".claude/rules/pstack-models.md"]
ARMS = ("plain", "bt-stack")
MINUTES = 20
SETTINGS = json.dumps({"sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False}})
PRELUDE = """import sys
failed = []
def check(name, ok):
    if not ok: failed.append(name)
exec(compile(open(sys.argv[1]).read(), sys.argv[1], "exec"))
print("\\n".join(failed)); sys.exit(bool(failed))
"""


def sh(cmd, cwd, **kw):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, **kw)


def git(cwd, *args):
    return sh(["git", "-c", "user.name=dev", "-c", "user.email=dev@example.com", *args], cwd).stdout


def make_repo(task, repo, arm, stack):
    repo.mkdir(parents=True)
    pinned = task / "repo.txt"
    if pinned.exists():
        source, commit = pinned.read_text().split()
        tar = subprocess.run(["git", "-C", Path(source).expanduser(), "archive", commit], capture_output=True, check=True).stdout
        subprocess.run(["tar", "x"], cwd=repo, input=tar, check=True)
    else:
        shutil.copytree(task / "files", repo, dirs_exist_ok=True)
    git(repo, "init", "-qb", "main")
    git(repo, "add", "-A"); git(repo, "commit", "-qm", "Initial commit")
    with open(repo / ".git/info/exclude", "a") as f:
        f.write(".claude\n__pycache__\n")
    git(repo, "config", "user.name", "dev"); git(repo, "config", "user.email", "dev@example.com")
    if arm == "bt-stack":
        shutil.copytree(stack, repo / ".claude/skills/bt-stack")
        (repo / ".claude/rules").mkdir(parents=True, exist_ok=True)
        for rule in RULES:
            if rule.exists():
                shutil.copy(rule, repo / ".claude/rules")


def edited(tree, *against):
    """When the last of a tree's changed files was written, in ns, or 0 if none changed."""
    paths = [tree / name for name in git(tree, "diff", "--name-only", "--no-renames", "-z", *against).split("\0") if name]
    there = [next(p for p in (path, *path.parents) if p.exists()) for path in paths]  # the folder, for a deleted file
    return max((p.stat().st_mtime_ns for p in there), default=0)


def changed_tree(repo, spare=None):
    """The work the run ended with: (a checkout of it, its diff, [why it may be the wrong one]).

    Looks at the repo, its worktrees, clones beside it, and every branch of them. The newest commit is compared with the
    newest uncommitted edit. A commit is cloned into spare, so loose files beside a checkout of it do not affect the grade.
    """
    base = git(repo, "rev-list", "--max-parents=0", "main").strip()
    stores = [repo, *(p.parent for p in sorted(repo.parent.glob("*/.git")) if p.is_dir() and p.parent != repo)]
    listed = [Path(l[9:]) for s in stores for l in git(s, "worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ")]
    heads = {t: git(t, "rev-parse", "HEAD").strip() for t in listed if t.exists()}
    for tree in heads:
        git(tree, "add", "-AN")

    def written(commit):
        """When a commit reached the disk, in ns: finer than its date, and on the same clock as an edit."""
        files = [s / ".git/objects" / commit[:2] / commit[2:] for s in stores]
        return min((f.stat().st_mtime_ns for f in files if f.exists()), default=dates.get(commit, 0) * 10**9)

    owner = {c: t for t in heads for c in (heads[t], *git(t, "for-each-ref", "--format=%(objectname)", "refs/heads").split())}
    built_on = {c for tip, t in owner.items() for c in git(t, "rev-list", tip).split()[1:]}
    dates = {c: int(git(t, "log", "-1", "--format=%ct", c)) for c, t in owner.items() if c not in built_on and git(t, "diff", base, c)}
    # New files alone may be scraps, so only edits to committed files count. Edits come after the commit they sit on.
    edits = {t: max(when, written(heads[t])) for t in heads if (when := edited(t, "--diff-filter=a", "HEAD"))}
    found = [(when, t, heads[t]) for t, when in edits.items()]
    found += [(written(c), None, c) for c, date in dates.items()
              if date == max(dates.values()) and c not in {heads[t] for t in edits}]
    found = found or [(edited(t, base), t, heads[t]) for t in heads if git(t, "diff", base)] or [(0, repo, base)]
    last = {}
    for when, tree, commit in found:
        if when == max(f[0] for f in found):
            last.setdefault(git(tree, "diff", base) if tree else git(owner[commit], "diff", base, commit), (tree, commit))
    diff, (tree, commit) = next(iter(last.items()))
    if not tree:
        tree = Path(spare or tempfile.mkdtemp()).resolve() / "branch-checkout"
        git(repo, "clone", "-qsn", str(owner[commit]), str(tree))
        git(tree, "checkout", "-q", "--detach", commit)
    return tree, diff, [f"cannot tell which work came last: {', '.join(sorted(c[:7] for _, c in last.values()))}"] if len(last) > 1 else []


def read_log(text):
    events = []
    for line in text.split("\n"):
        try:
            events.append(json.loads(line))
        except ValueError:
            pass  # a warning, or a line cut off by the time limit
    calls = [b for e in events if e["type"] == "assistant" for b in e["message"]["content"] if b["type"] == "tool_use"]
    named = {g.split("bt-stack/")[-1] for c in calls for g in re.findall(r"[\w./-]+\.md", json.dumps(c["input"]))}
    guides = {g for g in named if g != "README.md" and (STACK / g).exists()}
    result = next((e for e in reversed(events) if e["type"] == "result"), {})
    if result:
        # A run that wakes for a background agent logs a result per turn, and duration_ms covers only the last.
        stamps = [datetime.fromisoformat(e["timestamp"]) for e in events if e.get("timestamp")]
        span = (max(stamps) - min(stamps)).total_seconds() * 1000 if stamps else 0
        result = {**result, "duration_ms": max(result["duration_ms"], span)}
    return result, sorted(guides), sum(c["name"] == "Agent" for c in calls)


def one_run(folder, task, arm, model, stack):
    repo = folder / task.name
    make_repo(task, repo, arm, stack)
    prompt = (task / "prompt.md").read_text().strip()
    cmd = ["claude", "-p", ("/bt-stack " if arm == "bt-stack" else "") + prompt, "--model", model, "--setting-sources", "project",
           "--settings", SETTINGS, "--strict-mcp-config", "--no-session-persistence", "--permission-mode", "acceptEdits",
           "--allowedTools", "Agent Skill Bash",  # Bash stays inside the sandbox above
           "--add-dir", str(repo.parent), "--max-budget-usd", "8",
           "--output-format", "stream-json", "--verbose"]
    try:
        log = sh(cmd, repo, stdin=subprocess.DEVNULL, timeout=MINUTES * 60).stdout
    except subprocess.TimeoutExpired as e:
        log = (e.stdout or b"").decode()
    (repo.parent / "log.jsonl").write_text(log)
    return grade(folder)


def grade(folder):
    letter, n, name = re.fullmatch(r"([ab])(\d+)-(.+)", folder.name).groups()
    task, arm, repo = HERE / "tasks" / name, ARMS["ab".index(letter)], folder / name
    result, guides, agents = read_log((folder / "log.jsonl").read_text())
    reply = result.get("result") or ""
    with tempfile.TemporaryDirectory() as spare:
        tree, diff, failed = changed_tree(repo, spare)
        graded = sh([sys.executable, "-B", "-c", PRELUDE, task / "check.py"], tree, input=reply, timeout=60)
        failed += [l for l in graded.stdout.splitlines() if l] or (["check crashed: " + graded.stderr[-200:]] if graded.returncode else [])
        if (task / "files/tests").exists() and sh([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."], tree, timeout=60).returncode:
            failed.append("project tests")
    if result.get("subtype") != "success":
        failed.append(f"run ended: {result.get('subtype', 'timeout')}")
    added = [l for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    return {"task": task.name, "arm": arm, "n": int(n), "failed": failed, "usd": result.get("total_cost_usd"),
            "seconds": round(result["duration_ms"] / 1000) if result else None, "lines_added": len(added),
            "tests_added": sum("def test" in l for l in added), "agents": agents, "reply_words": len(reply.split()),
            "guides": guides, "denied": len(result.get("permission_denials", [])), "dir": str(repo.parent)}


def safely(job, folder, *args):
    """One broken run becomes a failed row, so the rest of a paid batch still gets its table."""
    try:
        return job(folder, *args)
    except Exception as e:
        letter, n, name = re.fullmatch(r"([ab])(\d+)-(.+)", folder.name).groups()
        return {"task": name, "arm": ARMS["ab".index(letter)], "n": int(n), "failed": [f"could not grade: {e!r}"], "usd": None,
                "seconds": None, "lines_added": None, "tests_added": None, "agents": None, "dir": str(folder)}


def show(value, form):
    return "unknown" if value is None else form.format(value)


def table(rows):
    print("\n| Task | Arm | Passed every check | Median cost | Median time | Lines added | Tests added | Agents |\n|---|---|---|---|---|---|---|---|")
    for task in sorted({r["task"] for r in rows}):
        for arm in ARMS:
            got = [r for r in rows if (r["task"], r["arm"]) == (task, arm)]
            if got:
                mid = lambda key: statistics.median(known) if (known := [r[key] for r in got if r[key] is not None]) else None
                print(f"| {task} | {arm} | {sum(not r['failed'] for r in got)} of {len(got)} | {show(mid('usd'), '${:.2f}')} | {show(mid('seconds'), '{:.0f} s')} "
                      f"| {show(mid('lines_added'), '{:.0f}')} | {show(mid('tests_added'), '{:.0f}')} | {show(mid('agents'), '{:.0f}')} |")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--model", default="opus")
    p.add_argument("--only", nargs="*", help="task names")
    p.add_argument("--jobs", type=int, default=8, help="runs at the same time")
    p.add_argument("--regrade", type=Path, metavar="FOLDER")
    args = p.parse_args()
    if args.regrade:
        rows = [safely(grade, log.parent) for log in sorted(args.regrade.resolve().glob("*/log.jsonl"))]
        for row in rows:
            if row["failed"]:
                print(f"{row['task']} {row['arm']} #{row['n']}: {'; '.join(row['failed'])}")
        return table(rows)
    tasks = [t for t in sorted((HERE / "tasks").iterdir()) if t.is_dir() and (not args.only or t.name in args.only)]
    for task in [t for t in tasks if (t / "repo.txt").exists()]:
        source = (task / "repo.txt").read_text().split()[0]
        if not Path(source).expanduser().exists():
            print(f"skipping {task.name}: no repo at {source}")
            tasks.remove(task)
    out = Path(tempfile.mkdtemp(prefix="work-")).resolve()
    print(out, flush=True)
    # One copy up front, so edits during a run change nothing. evals/ stays out, so no agent reads its own test.
    stack = out / "stack"
    shutil.copytree(STACK, stack, ignore=shutil.ignore_patterns(".git", "evals", "node_modules", "__pycache__"))
    rows = []
    with ThreadPoolExecutor(args.jobs) as pool, open(out / "results.jsonl", "w") as f:
        jobs = [pool.submit(safely, one_run, out / f"{'ab'[ARMS.index(arm)]}{n}-{t.name}", t, arm, args.model, stack)
                for n in range(1, args.runs + 1) for t in tasks for arm in ARMS]
        for job in as_completed(jobs):
            rows.append(row := job.result())
            f.write(json.dumps(row) + "\n"); f.flush()
            print(f"{row['task']} {row['arm']} #{row['n']}: {'; '.join(row['failed']) or 'pass'} ({show(row['usd'], '${:.2f}')}, {show(row['seconds'], '{} s')})", flush=True)
    table(rows)


if __name__ == "__main__":
    main()
