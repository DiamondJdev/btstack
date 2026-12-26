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
from pathlib import Path

HERE = Path(__file__).resolve().parent
STACK = HERE.parent
RULES = [Path.home() / ".claude/rules/common/bt-stack.md", Path.home() / ".claude/rules/pstack-models.md"]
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
    git(repo, "init", "-qb", "main"); git(repo, "add", "-A"); git(repo, "commit", "-qm", "Initial commit")
    git(repo, "config", "user.name", "dev"); git(repo, "config", "user.email", "dev@example.com")
    if arm == "bt-stack":
        shutil.copytree(stack, repo / ".claude/skills/bt-stack")
        (repo / ".claude/rules").mkdir()
        for rule in RULES:
            if rule.exists():
                shutil.copy(rule, repo / ".claude/rules")
        with open(repo / ".git/info/exclude", "a") as f:
            f.write(".claude\n")


def changed_tree(repo):
    """The checkout holding the work: the repo itself, a worktree, or a clone beside it."""
    base = git(repo, "rev-list", "--max-parents=0", "main").strip()
    trees = [Path(l[9:]) for l in git(repo, "worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ")]
    for tree in [*trees, *(p.parent for p in repo.parent.glob("*/.git"))]:
        git(tree, "add", "-AN")
        if diff := git(tree, "diff", base):
            return tree, diff
    return repo, ""


def read_log(text):
    events = [json.loads(l) for l in text.splitlines() if l.startswith("{")]
    calls = [b for e in events if e["type"] == "assistant" for b in e["message"]["content"] if b["type"] == "tool_use"]
    named = {g.split("bt-stack/")[-1] for c in calls for g in re.findall(r"[\w./-]+\.md", json.dumps(c["input"]))}
    guides = {g for g in named if g != "README.md" and (STACK / g).exists()}
    result = next((e for e in reversed(events) if e["type"] == "result"), {})
    return result, sorted(guides), sum(c["name"] == "Agent" for c in calls)


def one_run(task, arm, n, out, model, stack):
    repo = out / f"{'ab'[ARMS.index(arm)]}{n}-{task.name}" / task.name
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
    return grade(repo.parent)


def grade(folder):
    letter, n, name = re.fullmatch(r"([ab])(\d+)-(.+)", folder.name).groups()
    task, arm, repo = HERE / "tasks" / name, ARMS["ab".index(letter)], folder / name
    result, guides, agents = read_log((folder / "log.jsonl").read_text())
    reply = result.get("result") or ""
    tree, diff = changed_tree(repo)
    graded = sh([sys.executable, "-B", "-c", PRELUDE, task / "check.py"], tree, input=reply, timeout=60)
    failed = [l for l in graded.stdout.splitlines() if l] or (["check crashed: " + graded.stderr[-200:]] if graded.returncode else [])
    if (tree / "tests").exists() and sh([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."], tree).returncode:
        failed.append("project tests")
    if result.get("subtype") != "success":
        failed.append(f"run ended: {result.get('subtype', 'timeout')}")
    added = [l for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    return {"task": task.name, "arm": arm, "n": int(n), "failed": failed, "usd": result.get("total_cost_usd", 0),
            "seconds": round(result.get("duration_ms", 0) / 1000), "lines_added": len(added),
            "tests_added": sum("def test" in l for l in added), "agents": agents, "reply_words": len(reply.split()),
            "guides": guides, "denied": len(result.get("permission_denials", [])), "dir": str(repo.parent)}


def table(rows):
    print("\n| Task | Arm | Passed every check | Median cost | Median time | Lines added | Tests added | Agents |\n|---|---|---|---|---|---|---|---|")
    for task in sorted({r["task"] for r in rows}):
        for arm in ARMS:
            got = [r for r in rows if (r["task"], r["arm"]) == (task, arm)]
            if got:
                mid = lambda key: statistics.median(r[key] for r in got)
                print(f"| {task} | {arm} | {sum(not r['failed'] for r in got)} of {len(got)} | ${mid('usd'):.2f} | {mid('seconds'):.0f} s "
                      f"| {mid('lines_added'):.0f} | {mid('tests_added'):.0f} | {mid('agents'):.0f} |")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--model", default="opus")
    p.add_argument("--only", nargs="*", help="task names")
    p.add_argument("--jobs", type=int, default=8, help="runs at the same time")
    p.add_argument("--regrade", type=Path, metavar="FOLDER")
    args = p.parse_args()
    if args.regrade:
        rows = [grade(log.parent) for log in sorted(args.regrade.resolve().glob("*/log.jsonl"))]
        for row in rows:
            if row["failed"]:
                print(f"{row['task']} {row['arm']} #{row['n']}: {'; '.join(row['failed'])}")
        return table(rows)
    tasks = [t for t in sorted((HERE / "tasks").iterdir()) if t.is_dir() and (not args.only or t.name in args.only)]
    out = Path(tempfile.mkdtemp(prefix="work-")).resolve()
    print(out, flush=True)
    # One copy up front, so edits during a run change nothing. evals/ stays out, so no agent reads its own test.
    stack = out / "stack"
    shutil.copytree(STACK, stack, ignore=shutil.ignore_patterns(".git", "evals", "node_modules", "__pycache__"))
    rows = []
    with ThreadPoolExecutor(args.jobs) as pool, open(out / "results.jsonl", "w") as f:
        jobs = [pool.submit(one_run, t, arm, n, out, args.model, stack) for n in range(1, args.runs + 1) for t in tasks for arm in ARMS]
        for job in as_completed(jobs):
            rows.append(row := job.result())
            f.write(json.dumps(row) + "\n"); f.flush()
            print(f"{row['task']} {row['arm']} #{row['n']}: {'; '.join(row['failed']) or 'pass'} (${row['usd']:.2f}, {row['seconds']} s)", flush=True)
    table(rows)


if __name__ == "__main__":
    main()
