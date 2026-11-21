#!/usr/bin/env python3
"""Static queue graph validation; does not decide scoped review acceptance."""
import json
import sys
from pathlib import Path

def audit(queue):
    tasks = queue["tasks"]
    ids = [t["id"] for t in tasks]
    graph = {t["id"]: t.get("depends_on", []) for t in tasks}
    findings = []
    if len(ids) != len(graph):
        findings.append({"type": "duplicate_task_id"})
    for task, deps in graph.items():
        if len(deps) != len(set(deps)):
            findings.append({"type": "duplicate_dependency", "task": task})
        for dep in deps:
            if dep not in graph:
                findings.append({"type": "missing_dependency", "task": task, "dependency": dep})
    state, stack = {}, []
    def visit(node):
        if state.get(node) == 1:
            findings.append({"type": "dependency_cycle", "path": stack[stack.index(node):] + [node]})
            return
        if state.get(node) == 2:
            return
        state[node] = 1
        stack.append(node)
        for dep in graph[node]:
            if dep in graph:
                visit(dep)
        stack.pop()
        state[node] = 2
    for node in graph:
        visit(node)
    return findings

if __name__ == "__main__":
    findings = audit(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    print(json.dumps(findings, indent=2))
    sys.exit(bool(findings))
