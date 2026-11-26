"""Separate, exclusive PC1X Next and ChatGPT coordinator queues (source-level governance)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / "coordination"
COORD = Q / "coordinator-queue.json"
AGENT = Q / "queue.json"
STATES = {"pending", "in_progress", "submitted", "done", "blocked"}

class CoordinatorQueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = json.loads(COORD.read_text(encoding="utf-8"))
        cls.a = json.loads(AGENT.read_text(encoding="utf-8"))

    def test_two_separate_owner_queues_and_unique_ids(self):
        self.assertEqual(self.c["queue_owner"], "ChatGPT coordinator")
        self.assertEqual(self.a["executor"], "PC1X Next")
        ours = [t["id"] for t in self.c["tasks"]]
        theirs = [t["id"] for t in self.a["tasks"]]
        self.assertEqual(len(ours), len(set(ours)))
        self.assertEqual(len(theirs), len(set(theirs)))
        self.assertFalse(set(ours) & set(theirs))
        self.assertTrue(all(x.startswith("C-PC1X-") for x in ours))
        self.assertTrue(all(x.startswith("PC1X-") for x in theirs))

    def test_coordinator_tasks_belong_here_and_files_exist(self):
        ids = {t["id"] for t in self.c["tasks"]} | {t["id"] for t in self.a["tasks"]}
        for task in self.c["tasks"]:
            self.assertEqual(task["owner"], "ChatGPT coordinator")
            self.assertIn(task["status"], STATES)
            # P0 (0) is the highest urgency and is valid in both queues.
            self.assertIs(type(task["priority"]), int)
            self.assertIn(task["priority"], range(0, 4))
            self.assertTrue(set(task["depends_on"]).issubset(ids))
            self.assertNotIn(task["id"], task["depends_on"])
            # Older completed coordinator work may use its review or result report
            # as the canonical task record. Accept only the repository's known
            # coordination locations and still require the referenced file below.
            self.assertTrue(task["task_file"].startswith((
                "coordination/coordinator-tasks/",
                "coordination/coordinator-results/",
                "coordination/reviews/",
            )))
            result_dir = task["result_dir"]
            self.assertTrue(result_dir.startswith((
                "coordination/coordinator-results/",
            )) or result_dir == "docs/sound-design")
            self.assertTrue((ROOT / task["task_file"]).is_file())
            if task["status"] == "done":
                result_path = ROOT / result_dir
                result_report = result_path / "REPORT.md"
                documented_artifacts = (
                    list(result_path.glob("*.md"))
                    if result_dir == "docs/sound-design"
                    else []
                )
                review_record = ROOT / task["task_file"]
                review_is_canonical_result = (
                    task["task_file"].startswith("coordination/reviews/")
                    and review_record.is_file()
                )
                self.assertTrue(
                    result_report.is_file()
                    or any(path.stat().st_size > 0 for path in documented_artifacts)
                    or review_is_canonical_result,
                    task["id"],
                )

    def test_codex_new_tasks_and_existing_work(self):
        tasks = {t["id"]: t for t in self.a["tasks"]}
        for key in ("PC1X-033", "PC1X-034", "PC1X-035"):
            self.assertEqual(tasks[key]["owner"], "PC1X Next")
            self.assertTrue((ROOT / tasks[key]["task_file"]).is_file())
        self.assertIn(tasks["PC1X-032"]["status"], ("in_progress", "submitted", "accepted"))

    def test_mission_v3_external_ai_editor_target_real_pc1x_engine(self):
        mission = (ROOT / "docs/SOUND-DESIGN-MISSION.md").read_text(encoding="utf-8")
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        rules = (Q / "DUAL-QUEUE-RULES.md").read_text(encoding="utf-8")
        schema = json.loads((ROOT / "schemas/sound-design-brief.schema.json").read_text(encoding="utf-8"))
        baseline = json.loads((ROOT / "evidence/sound-design-capability-baseline-v0.1.json").read_text(encoding="utf-8"))
        self.assertIn("editor", mission.lower())
        self.assertIn("ai esterna", mission.lower())
        self.assertIn("mcp", mission.lower())
        self.assertIn("schema", mission.lower())
        self.assertIn("motore sonoro interno", mission)
        self.assertIn("coordinator-queue.json", rules)
        self.assertIn("SOUND-DESIGN-MISSION.md", agents)
        self.assertEqual(schema["properties"]["target_instrument"]["const"], "Kurzweil PC1X internal sound engine")
        self.assertEqual(baseline["counts"]["candidate_fields"], 56)
        self.assertEqual(baseline["counts"]["general_android_write_allowed"], 0)

if __name__ == "__main__":
    unittest.main()
