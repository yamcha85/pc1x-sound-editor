"""Full Draft 2020-12 validation of the 56 projected read-only view records.

Requires jsonschema; fails explicitly when dependency is absent (no silent fallback).
Run: python -m unittest tests/test_pc1x_parameter_view_all_instances.py
No MIDI, Android, proprietary dumps, or hardware access.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pc1x_parameter_view_projection import build_views


class ParameterViewAllInstances(unittest.TestCase):
    def test_all_56_records_against_full_schema(self):
        try:
            from jsonschema import Draft202012Validator
        except ImportError as exc:
            self.fail("Full Draft 2020-12 check requires: python -m pip install jsonschema; " + str(exc))
        schema = json.loads((ROOT / "schemas/pc1x-parameter-view-v0.1.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        atlas = json.loads((ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json").read_text(encoding="utf-8"))
        matrix = json.loads((ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json").read_text(encoding="utf-8"))
        views = build_views(atlas, matrix)
        self.assertEqual(56, len(views))
        for index, view in enumerate(views, start=1):
            with self.subTest(index=index, parameter_id=view["parameter_id"]):
                errors = list(validator.iter_errors(view))
                self.assertFalse(errors, "; ".join(str(e) for e in errors))
                self.assertIsNone(view["display"]["value"])
                self.assertIsNone(view["display"]["domain"])
                self.assertFalse(view["capability"]["offline_editable"])
                self.assertFalse(view["capability"]["device_writable"])
                self.assertFalse(view["evidence"]["pc1x_verified"])
                self.assertTrue(view["evidence"]["missing_proof"])


if __name__ == "__main__":
    unittest.main()
