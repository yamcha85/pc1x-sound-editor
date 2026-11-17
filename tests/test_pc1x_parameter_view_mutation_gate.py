"""Coordinator-only mutation gate for projected read-only views (no device I/O)."""
import copy
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pc1x_parameter_view_projection import ATLAS, MATRIX, build_views


class ViewMutationGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema = json.loads((ROOT / "schemas/pc1x-parameter-view-v0.1.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        cls.validator = Draft202012Validator(schema)
        atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
        matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
        cls.views = build_views(atlas, matrix)

    def test_each_candidate_validates_and_cannot_claim_verified_or_editable(self):
        self.assertEqual(len(self.views), 56)
        for card in self.views:
            with self.subTest(parameter_id=card["parameter_id"]):
                self.validator.validate(card)
                for section, key, value in (
                    ("evidence", "pc1x_verified", True),
                    ("evidence", "missing_proof", []),
                    ("capability", "offline_editable", True),
                    ("capability", "device_writable", True),
                ):
                    mutated = copy.deepcopy(card)
                    mutated[section][key] = value
                    self.assertFalse(self.validator.is_valid(mutated), (card["parameter_id"], section, key))

    def test_unknown_scope_not_silently_promoted(self):
        for card in self.views:
            with self.subTest(parameter_id=card["parameter_id"]):
                self.assertEqual(card["scope"]["os"], "unknown")
                self.assertIsNone(card["scope"]["algorithm"])
                self.assertIsNone(card["scope"]["layer"])
                self.assertIsNone(card["display"]["value"])
                self.assertIsNone(card["display"]["domain"])


if __name__ == "__main__":
    unittest.main()
