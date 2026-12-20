import unittest
from unittest.mock import patch

from tools import run_task_checks as checks


class TaskCheckScopeTests(unittest.TestCase):
    def test_only_passive_documents_and_manifests_use_focused_checks(self):
        accepted = [
            "AGENTS.md",
            "docs/FEATURES.md",
            "coordination/tasks/PC1X-164-example.md",
            "coordination/queue.json",
            "coordination/coordinator-queue.json",
            "coordination/hardware-queue.json",
            "coordination/results/PC1X-164/manifest.json",
            "coordination/coordinator-results/C-PC1X-083/manifest.json",
        ]
        rejected = [
            "tools/run_task_checks.py",
            "android/app/build.gradle.kts",
            "schemas/example.json",
            "tests/fixtures/example.json",
            "coordination/results/PC1X-047/parameter-gap-inventory.json",
            "coordination/results/PC1X-164/detail.json",
            "coordination/coordinator-results/C-PC1X-077/verify_review.py",
            "coordination/manifest.json",
            "manifest.json",
        ]
        self.assertTrue(all(checks.metadata_path(path) for path in accepted))
        self.assertFalse(any(checks.metadata_path(path) for path in rejected))

    def test_changed_metadata_is_nonempty_and_fail_closed(self):
        valid = "0" * 40

        def changed(diff, untracked=""):
            with patch.object(checks.subprocess, "check_call", return_value=0), \
                    patch.object(checks, "git", side_effect=[diff, untracked]):
                return checks.changed_metadata(valid)

        self.assertEqual(
            changed("docs/FEATURES.md\ncoordination/results/PC1X-164/manifest.json"),
            ["docs/FEATURES.md", "coordination/results/PC1X-164/manifest.json"],
        )
        self.assertEqual(changed("", "coordination/queue.json"), ["coordination/queue.json"])
        self.assertIsNone(changed(""))
        self.assertIsNone(changed("docs/FEATURES.md\ntools/example.py"))
        self.assertIsNone(changed("coordination/results/PC1X-164/detail.json"))
        self.assertIsNone(checks.changed_metadata("not-a-sha"))
        with patch.object(checks.subprocess, "check_call", side_effect=checks.subprocess.SubprocessError):
            self.assertIsNone(checks.changed_metadata(valid))

    def test_plan_separates_focused_metadata_from_full_gate(self):
        metadata = ["docs/FEATURES.md", "coordination/queue.json"]
        focused = checks.plan(False, metadata)
        self.assertEqual(
            [name for name, _, _ in focused],
            ["metadata-json", "coordination-queue", "coordinator-queue"],
        )
        self.assertIn("coordination/queue.json", focused[0][1])
        self.assertFalse(any(name == "android" for name, _, _ in focused))
        self.assertEqual(len(checks.plan(False, ["docs/FEATURES.md"])), 2)

        full = checks.plan(True)
        names = [name for name, _, _ in full]
        self.assertIn("python-tests", names)
        self.assertIn("catalog", names)
        self.assertEqual(names[-1], "android")


if __name__ == "__main__":
    unittest.main()
