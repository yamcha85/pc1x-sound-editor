#!/usr/bin/env python3
"""Audit queue dependency gates without treating submitted work as accepted."""
import json
import sys
from pathlib import Path

def audit(queue):
    tasks = queue["tasks"]
    ids = {t["id"]: t for t in tasks}
    if len(ids) != len(tasks):
        raise ValueError("duplicate task IDs")
    findings = []
    for t in tasks:
        deps = t.get("depends_on", [])
        missing = [d for d in deps if d not in ids]
        unaccepted = [d for d in deps if d in ids and ids[d]["status"] != "accepted"]
        if missing:
            findings.append({"task": t["id"], "type": "missing_dependency", "ids": missing})
        if t["status"] == "accepted" and unaccepted:
            findings.append({"task": t["id"], "type": "accepted_with_unaccepted_dependency", "ids": unaccepted})
        if t["status"] in ("pending", "submitted", "in_progress") and unaccepted:
            findings.append({"task": t["id"], "type": "not_integration_ready", "ids": unaccepted})
    return findings

if __name__ == "__main__":
    result = audit(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    print(json.dumps(result, indent=2))
    sys.exit(1 if any(x["type"] in ("missing_dependency", "accepted_with_unaccepted_dependency") for x in result) else 0)
