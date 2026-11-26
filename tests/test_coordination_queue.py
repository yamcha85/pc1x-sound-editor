"""Safety and structure checks for the GitHub handoff work queue."""
from pathlib import Path
import json
import unittest
from graphlib import CycleError, TopologicalSorter

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "coordination" / "queue.json"
ALLOWED_STATES = {"pending", "in_progress", "submitted", "accepted", "blocked"}

def validate_dependencies(*queues):
    tasks = [task for queue in queues for task in queue["tasks"]]
    ids = [task["id"] for task in tasks]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate task ID")
    graph = {}
    for task in tasks:
        dependencies = task["depends_on"]
        if not set(dependencies).issubset(ids):
            raise ValueError("Unknown dependency")
        graph[task["id"]] = set(dependencies)
    try:
        tuple(TopologicalSorter(graph).static_order())
    except CycleError as exc:
        raise ValueError("Cyclic dependency") from exc

class CoordinationQueueTests(unittest.TestCase):
    def test_queue_valid_and_task_files_exist(self):
        q = json.loads(QUEUE.read_text(encoding="utf-8"))
        self.assertEqual(q["protocol_version"], "1.0")
        self.assertEqual(q["project"], "kurzweil-pc1x-research")
        self.assertGreater(len(q["tasks"]), 0)
        ids = {t["id"] for t in q["tasks"]}
        self.assertEqual(len(ids), len(q["tasks"]))
        coordinator = json.loads((ROOT / "coordination" / "coordinator-queue.json").read_text(encoding="utf-8"))
        validate_dependencies(q, coordinator)
        for t in q["tasks"]:
            self.assertIn(t["status"], ALLOWED_STATES)
            # 0 is the queue's valid P0 (highest urgency) priority.
            self.assertIs(type(t["priority"]), int)
            self.assertIn(t["priority"], range(0, 4))
            self.assertIn(t["owner"], ("PC1X Next", "ChatGPT coordinator"))
            self.assertTrue((ROOT / t["task_file"]).is_file(), t["id"])
            self.assertTrue(t["result_dir"].startswith("coordination/results/"))
            self.assertNotIn(t["id"], t["depends_on"])

    def test_cross_queue_dependency_failures(self):
        agent = {"tasks": [{"id": "A", "depends_on": ["B"]}]}
        coordinator = {"tasks": [{"id": "B", "depends_on": []}]}
        validate_dependencies(agent, coordinator)
        for other in (
            {"tasks": []},
            {"tasks": [{"id": "A", "depends_on": []}]},
            {"tasks": [{"id": "B", "depends_on": ["A"]}]},
        ):
            with self.subTest(other=other), self.assertRaises(ValueError):
                validate_dependencies(agent, other)

    def test_entrypoints_exist(self):
        for p in ("AGENTS.md", "coordination/PROTOCOL.md", "coordination/WORKBOARD.md"):
            self.assertTrue((ROOT / p).is_file(), p)

if __name__ == "__main__":
    unittest.main()
