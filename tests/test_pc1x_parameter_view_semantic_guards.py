"""Coordinator regression: projected candidate views never imply PC1X write capability.

These are offline structural tests, not a hardware, SysEx or Android validation.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pc1x_parameter_view_projection import ATLAS, MATRIX, build_views


class SemanticGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
        cls.matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
        cls.cards = build_views(cls.atlas, cls.matrix)

    def test_all_cards_are_non_actionable_and_have_no_inferred_values(self):
        self.assertEqual(len(self.cards), 56)
        for card in self.cards:
            with self.subTest(parameter_id=card["parameter_id"]):
                self.assertIsNone(card["display"]["value"])
                self.assertIsNone(card["display"]["domain"])
                self.assertIsNone(card["display"]["unit"])
                self.assertEqual(card["capability"]["readable"], "unknown")
                self.assertIs(card["capability"]["offline_editable"], False)
                self.assertIs(card["capability"]["device_writable"], False)
                self.assertIs(card["evidence"]["pc1x_verified"], False)
                self.assertEqual(card["scope"]["os"], "unknown")
                self.assertEqual(card["dependencies"]["completeness"], "unknown")

    def test_field_specific_proof_is_not_dropped(self):
        for card, row in zip(self.cards, self.matrix["fields"]):
            with self.subTest(parameter_id=card["parameter_id"]):
                self.assertEqual(card["parameter_id"], row["id"])
                self.assertEqual(card["evidence"]["missing_proof"], [row["missing_proof"]])
                self.assertIn(row["device_field_level_status"], card["capability"]["block_reason"])


if __name__ == "__main__":
    unittest.main()
