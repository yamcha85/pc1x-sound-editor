"""Find PC1X research without loading reports into the conversation."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

if __package__:
    from .coordination_snapshot import ROOT, SOURCES
else:
    from coordination_snapshot import ROOT, SOURCES


def report_matches(terms):
    command = ["git", "grep", "-ilF", "--all-match"]
    for term in terms:
        command.extend(["-e", term])
    command.extend(["--", "coordination/results/*/REPORT.md",
                    "coordination/coordinator-results/*/REPORT.md"])
    result = subprocess.run(command, cwd=ROOT, capture_output=True, encoding="utf-8")
    if result.returncode not in (0, 1):
        raise ValueError(result.stderr.strip())
    return set(result.stdout.splitlines())


def search(terms, include_reports=False):
    matches = report_matches(terms) if include_reports else set()
    words = [term.casefold() for term in terms]
    rows = []
    for _, path, _ in SOURCES:
        tasks = json.loads((ROOT / path).read_bytes())["tasks"]
        for task in tasks:
            title = task["title"]
            key = f'{task["id"]} {title}'.casefold()
            summary = str(task.get("evidence") or "")
            directory = Path(task["result_dir"])
            report = (directory / "REPORT.md").as_posix()
            if all(word in key for word in words):
                rank = 0 if task["id"].casefold() in words else 1
            elif all(word in key + " " + summary.casefold() for word in words):
                rank = 2
            elif report in matches:
                rank = 3
            else:
                continue
            links = []
            if (ROOT / directory).is_dir():
                links = sorted(
                    (directory / file.name).as_posix()
                    for file in (ROOT / directory).iterdir()
                    if file.name.casefold() in {"report.md", "manifest.json"} and file.is_file()
                )
            rows.append((rank, task.get("updated_at_utc") or "", task, links))
    rows.sort(key=lambda row: row[1], reverse=True)
    rows.sort(key=lambda row: row[0])
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", nargs="+", help="literal terms, all required")
    parser.add_argument("--reports", action="store_true", help="also search tracked reports")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()
    if args.limit < 1 or any(not term.strip() for term in args.terms):
        parser.error("Use nonempty terms and a positive limit")
    try:
        rows = search(args.terms, args.reports)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{len(rows)} matches, showing {min(len(rows), args.limit)}")
    for _, _, task, links in rows[:args.limit]:
        print(f'{task["id"]} [{task["status"]}] {task["title"]}')
        print("  " + " ".join(links or [task["task_file"]]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
