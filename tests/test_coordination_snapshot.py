import json
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.coordination_snapshot import SOURCES, main, snapshot


ROOT = Path(__file__).resolve().parents[1]


def task(ident, state, *, priority=1, deps=()):
    return {"id": ident, "status": state, "priority": priority, "depends_on": list(deps),
            "title": "Synthetic task", "task_file": "coordination/tasks/synthetic.md"}


def queues(agent, coordinator):
    return [(SOURCES[0][0], {"tasks": agent}, SOURCES[0][2]),
            (SOURCES[1][0], {"tasks": coordinator}, SOURCES[1][2])]


class CoordinationSnapshotTests(unittest.TestCase):
    def test_compact_cross_queue_and_cached_refs(self):
        data = queues([task("PC1X-164", "pending", priority=0, deps=["C-PC1X-001"]),
                       task("PC1X-163", "accepted")],
                      [task("C-PC1X-001", "done")])
        rows = snapshot(data, ["origin/codex/pc1x-164-fix", "origin/codex/pc1x-1640", "origin/other"])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["dependencies"], {"C-PC1X-001": "done"})
        self.assertEqual(rows[0]["cached_matching_remote_refs"], ["origin/codex/pc1x-164-fix"])

    def test_priority_and_status_are_not_silently_inferred(self):
        rows = snapshot(queues([task("PC1X-001", "blocked", priority=2),
                                task("PC1X-002", "submitted", priority=0)], []), [])
        self.assertEqual([row["id"] for row in rows], ["PC1X-002", "PC1X-001"])
        self.assertNotIn("ready", rows[0])

    def test_rejects_invalid_data_and_missing_dependencies(self):
        invalid = [
            queues([task("PC1X-001", "pending"), task("PC1X-001", "pending")], []),
            queues([task("PC1X-001", "pending", deps=["C-PC1X-999"])], []),
            queues([task("PC1X-001", "pending", priority=True)], []),
            queues([task("PC1X-001", "invented")], []),
            queues([task("PC1X-001", "pending", deps=["C-PC1X-001", "C-PC1X-001"])],
                   [task("C-PC1X-001", "done")]),
            queues([task("PC1X-001", "pending", deps=["C-PC1X-001"])],
                   [task("C-PC1X-001", "in_progress", deps=["PC1X-001"])]),
            [("executor", {}, SOURCES[0][2])],
        ]
        for case in invalid:
            with self.subTest(case=case), self.assertRaises(ValueError):
                snapshot(case, [])

    def test_cli_outputs_compact_valid_json(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools/coordination_snapshot.py")],
                                cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8")
        data = json.loads(result.stdout)
        self.assertIn("cached refs only", data["notice"])
        self.assertTrue(data["head"])
        self.assertIsInstance(data["dirty"], bool)
        self.assertIsInstance(data["unfinished"], list)

    def test_missing_queue_fails_without_partial_output(self):
        with tempfile.TemporaryDirectory() as directory, patch("tools.coordination_snapshot.ROOT", Path(directory)), \
                patch.object(sys, "argv", ["coordination_snapshot.py"]), \
                patch("sys.stdout", new_callable=io.StringIO) as stdout, \
                patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self.assertEqual(main(), 1)
            self.assertEqual(stdout.getvalue(), "")
            self.assertIn("snapshot failed", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
