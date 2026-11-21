"""Safety and structure checks for the GitHub handoff work queue."""
from pathlib import Path
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "coordination" / "queue.json"
ALLOWED_STATES = {"pending", "in_progress", "submitted", "accepted", "blocked"}

class CoordinationQueueTests(unittest.TestCase):
    def test_queue_valid_and_task_files_exist(self):
        q = json.loads(QUEUE.read_text(encoding="utf-8"))
        self.assertEqual(q["protocol_version"], "1.0")
        self.assertEqual(q["project"], "kurzweil-pc1x-research")
        self.assertGreater(len(q["tasks"]), 0)
        ids = {t["id"] for t in q["tasks"]}
        self.assertEqual(len(ids), len(q["tasks"]))
        for t in q["tasks"]:
            self.assertIn(t["status"], ALLOWED_STATES)
            # 0 is the queue's valid P0 (highest urgency) priority.
            self.assertIs(type(t["priority"]), int)
            self.assertIn(t["priority"], range(0, 4))
            self.assertIn(t["owner"], ("PC1X Next", "ChatGPT coordinator"))
            self.assertTrue((ROOT / t["task_file"]).is_file(), t["id"])
            self.assertTrue(t["result_dir"].startswith("coordination/results/"))
            self.assertTrue(set(t["depends_on"]).issubset(ids))
            self.assertNotIn(t["id"], t["depends_on"])

    def test_entrypoints_exist(self):
        for p in ("AGENTS.md", "coordination/PROTOCOL.md", "coordination/WORKBOARD.md"):
            self.assertTrue((ROOT / p).is_file(), p)

if __name__ == "__main__":
    unittest.main()
