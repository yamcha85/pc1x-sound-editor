"""Coordinator-only structural checks for the read-only UI view contract."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/pc1x-parameter-view-v0.1.schema.json"

class ParameterViewContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_required_sections(self):
        self.assertEqual(set(self.schema["required"]), set(self.schema["properties"]))
        self.assertFalse(self.schema["additionalProperties"])

    def test_candidate_cannot_become_editable(self):
        capability = self.schema["properties"]["capability"]
        self.assertEqual(capability["properties"]["offline_editable"]["const"], False)
        self.assertEqual(capability["properties"]["device_writable"]["const"], False)
        self.assertIn("block_reason", capability["required"])
        self.assertEqual(capability["properties"]["block_reason"]["minLength"], 1)

    def test_unknowns_are_explicit(self):
        scope = self.schema["properties"]["scope"]["properties"]
        self.assertIn("null", scope["algorithm"]["type"])
        self.assertIn("null", scope["layer"]["type"])
        self.assertIn("unknown", self.schema["properties"]["dependencies"]["properties"]["completeness"]["enum"])

    def test_missing_catalog_not_unsupported(self):
        states = self.schema["properties"]["taxonomy"]["properties"]["catalog_status"]["enum"]
        self.assertIn("not_catalogued", states)
        self.assertNotIn("unsupported_by_device", states)

if __name__ == "__main__":
    unittest.main()
