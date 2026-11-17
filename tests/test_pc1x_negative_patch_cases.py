import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CASES = ROOT / "coordination" / "coordinator-results" / "C-PC1X-014" / "negative-patch-cases.json"

class NegativePatchCaseContract(unittest.TestCase):
    def test_cases_are_unique_and_fail_closed(self):
        data = json.loads(CASES.read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], "pc1x-negative-patch-cases/0.1")
        self.assertGreaterEqual(len(data["cases"]), 8)
        ids = [case["id"] for case in data["cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        for case in data["cases"]:
            with self.subTest(case=case["id"]):
                self.assertEqual(case["expected"], "deny")
                self.assertIs(case["atomic"], True)
                self.assertTrue(case["mutation"].strip())
                self.assertTrue(case["code"].strip())
                self.assertIn(case["stage"], {"lookup", "capability", "context", "transaction", "schema"})

if __name__ == "__main__":
    unittest.main()
