import argparse
import json
import sys
from datetime import date
from pathlib import Path


def load(path):
    return json.loads(Path(path).read_text())


def overdue(task, today):
    return not task["done"] and task["due"] < today


def notice(tasks, today):
    late = sum(overdue(t, today) for t in tasks)
    if late:
        print(f"! {late} overdue")


def report(tasks):
    if not tasks:
        print("no tasks")
    for t in tasks:
        print(f"[{'x' if t['done'] else ' '}] {t['title']:<20} {t['due']}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tasks")
    parser.add_argument("--file", default="tasks.json")
    parser.add_argument("--today", default=date.today().isoformat())
    sub = parser.add_subparsers(dest="command", required=True)
    rep = sub.add_parser("report")
    rep.add_argument("--open", action="store_true", help="only unfinished tasks")
    args = parser.parse_args(argv)

    tasks = load(args.file)
    notice(tasks, args.today)
    if args.command == "report":
        report([t for t in tasks if not (args.open and t["done"])])
    return 0


if __name__ == "__main__":
    sys.exit(main())
