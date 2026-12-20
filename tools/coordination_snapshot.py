#!/usr/bin/env python3
"""Compact, read-only view of the ordinary queues and cached remote branches."""
import json
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
SOURCES = (("executor", "coordination/queue.json", {"pending", "in_progress", "submitted", "accepted", "blocked"}),
           ("coordinator", "coordination/coordinator-queue.json", {"pending", "in_progress", "submitted", "done", "blocked"}))
TERMINAL = {"accepted", "done"}


def snapshot(queues, remote_refs):
    """Validate both queues and return only unfinished task metadata.

    This does not determine task readiness: specs can impose stricter gates.
    """
    all_tasks = {}
    for role, document, allowed in queues:
        if not isinstance(document, dict) or not isinstance(document.get("tasks"), list):
            raise ValueError(f"{role}: missing tasks array")
        for task in document["tasks"]:
            if not isinstance(task, dict):
                raise ValueError(f"{role}: invalid task")
            ident, state, priority = task.get("id"), task.get("status"), task.get("priority")
            dependencies = task.get("depends_on")
            prefix = "C-PC1X-" if role == "coordinator" else "PC1X-"
            if not isinstance(ident, str) or not re.fullmatch(prefix + r"\d+", ident):
                raise ValueError(f"{role}: invalid task id")
            if ident in all_tasks:
                raise ValueError(f"duplicate task id: {ident}")
            if not isinstance(state, str) or state not in allowed or type(priority) is not int or priority not in range(4):
                raise ValueError(f"{ident}: invalid status or priority")
            if not isinstance(dependencies, list) or any(not isinstance(dep, str) for dep in dependencies):
                raise ValueError(f"{ident}: invalid dependencies")
            if not isinstance(task.get("task_file"), str) or not isinstance(task.get("title"), str):
                raise ValueError(f"{ident}: missing task file or title")
            all_tasks[ident] = (role, task)

    graph = {}
    for ident, (_, task) in all_tasks.items():
        dependencies = task["depends_on"]
        if len(dependencies) != len(set(dependencies)) or any(dep not in all_tasks for dep in dependencies):
            raise ValueError(f"{ident}: duplicate or missing dependency")
        graph[ident] = set(dependencies)
    try:
        tuple(TopologicalSorter(graph).static_order())
    except CycleError as exc:
        raise ValueError("cyclic dependencies") from exc

    unfinished = []
    for ident, (role, task) in all_tasks.items():
        if task["status"] in TERMINAL:
            continue
        # Heuristic only: a ref can be stale, unrelated or already merged.
        pattern = re.compile(r"(?<![a-z0-9])" + re.escape(ident) + r"(?![0-9])", re.IGNORECASE)
        refs = sorted(ref for ref in remote_refs if pattern.search(ref))
        unfinished.append({
            "id": ident, "role": role, "status": task["status"], "priority": task["priority"],
            "title": task["title"], "task_file": task["task_file"],
            "dependencies": {dep: all_tasks[dep][1]["status"] for dep in task["depends_on"]},
            "cached_matching_remote_refs": refs,
        })
    return sorted(unfinished, key=lambda row: (row["priority"], row["id"]))


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], stderr=subprocess.PIPE,
                                   text=True, encoding="utf-8", errors="replace").strip()


def main():
    if len(sys.argv) != 1:
        print("usage: python tools/coordination_snapshot.py", file=sys.stderr)
        return 2
    try:
        queues = [(role, json.loads((ROOT / path).read_text(encoding="utf-8")), allowed)
                  for role, path, allowed in SOURCES]
        refs = git("for-each-ref", "--format=%(refname:short)", "refs/remotes").splitlines()
        tasks = snapshot(queues, refs)
        result = {
            "head": git("rev-parse", "HEAD"),
            "branch": git("branch", "--show-current") or "DETACHED",
            "dirty": bool(git("status", "--porcelain")),
            "notice": "Local queues and cached refs only; fetch separately. Branch matches are heuristic, not PR status or claims; check task-specific gates and concurrency.",
            "unfinished": tasks,
        }
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"snapshot failed: {exc}", file=sys.stderr)
        return 1
    # ASCII-safe so the compact output decodes identically regardless of the
    # console/locale encoding used when this command is run in a subprocess.
    print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
