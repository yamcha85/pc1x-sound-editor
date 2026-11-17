"""Coordinator-only integration gate: atlas -> 56 read-only view records -> JSON Schema.

No hardware, MIDI, Android or SysEx access. Optional jsonschema validates Draft 2020-12
when installed; structural fail-closed checks always run with Python stdlib.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pc1x_parameter_view_projection import build_views

class ProjectedViewSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = json.loads((ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json").read_text(encoding="utf-8"))
        cls.matrix = json.loads((ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json").read_text(encoding="utf-8"))
        cls.schema = json.loads((ROOT / "schemas/pc1x-parameter-view-v0.1.schema.json").read_text(encoding="utf-8"))
        cls.views = build_views(cls.atlas, cls.matrix)

    def test_all_56_are_unique_readonly_and_keep_field_evidence(self):
        self.assertEqual(len(self.views), 56)
        self.assertEqual(len({v["parameter_id"] for v in self.views}), 56)
        for view, field, evidence in zip(self.views, self.atlas["fields"], self.matrix["fields"]):
            with self.subTest(parameter=field["id"]):
                self.assertEqual(view["parameter_id"], field["id"])
                self.assertFalse(view["capability"]["offline_editable"])
                self.assertFalse(view["capability"]["device_writable"])
                self.assertFalse(view["evidence"]["pc1x_verified"])
                self.assertEqual(view["evidence"]["missing_proof"], [evidence["missing_proof"]])
                self.assertIn(evidence["device_field_level_status"], view["capability"]["block_reason"])
                self.assertIsNone(view["display"]["value"])
                self.assertIsNone(view["display"]["domain"])
                self.assertEqual(view["scope"]["os"], "unknown")

    def test_every_view_against_full_draft_2020_12_schema(self):
        try:
            from jsonschema import Draft202012Validator
        except ImportError:
            self.skipTest("Install jsonschema to run the complete Draft 2020-12 gate; not a pass")
        Draft202012Validator.check_schema(self.schema)
        validator = Draft202012Validator(self.schema)
        for view in self.views:
            with self.subTest(parameter=view["parameter_id"]):
                errors = list(validator.iter_errors(view))
                self.assertEqual(errors, [], [e.message for e in errors])

if __name__ == "__main__":
    unittest.main()
