"""Offline tests for the 56-field read-only view projection."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pc1x_parameter_view_projection import build_views, ATLAS, MATRIX

class ProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
        cls.matrix = json.loads(MATRIX.read_text(encoding="utf-8"))

    def test_all_56_unique_and_locked(self):
        cards = build_views(self.atlas, self.matrix)
        self.assertEqual(len(cards), 56)
        self.assertEqual(len({c["parameter_id"] for c in cards}), 56)
        for card in cards:
            self.assertIsNone(card["scope"]["layer"])
            self.assertEqual(card["scope"]["os"], "unknown")
            self.assertEqual(card["taxonomy"]["family"], "unknown")
            self.assertFalse(card["evidence"]["pc1x_verified"])
            self.assertTrue(card["evidence"]["missing_proof"])
            self.assertFalse(card["capability"]["offline_editable"])
            self.assertFalse(card["capability"]["device_writable"])

    def test_preserves_field_specific_evidence(self):
        cards = build_views(self.atlas, self.matrix)
        for card, row in zip(cards, self.matrix["fields"]):
            self.assertEqual(card["evidence"]["missing_proof"], [row["missing_proof"]])
            self.assertIn(row["device_field_level_status"], card["capability"]["block_reason"])

    def test_rejects_inconsistent_field_write_flag(self):
        for value in (True, None, 0):
            m = copy.deepcopy(self.matrix)
            m["fields"][0]["edit_allowed_in_android_general"] = value
            with self.assertRaises(ValueError):
                build_views(self.atlas, m)

    def test_rejects_missing_field_evidence(self):
        m = copy.deepcopy(self.matrix)
        m["fields"][0].pop("missing_proof")
        with self.assertRaises(ValueError):
            build_views(self.atlas, m)

    def test_rejects_write_allowlist(self):
        m = copy.deepcopy(self.matrix)
        m["general_android_write_allowlist"] = ["any"]
        with self.assertRaises(ValueError):
            build_views(self.atlas, m)

    def test_rejects_missing_candidate(self):
        a = copy.deepcopy(self.atlas)
        a["fields"].pop()
        with self.assertRaises(ValueError):
            build_views(a, self.matrix)

    def test_rejects_reordered_candidate(self):
        m = copy.deepcopy(self.matrix)
        m["fields"][0], m["fields"][1] = m["fields"][1], m["fields"][0]
        with self.assertRaises(ValueError):
            build_views(self.atlas, m)

    def test_rejects_blank_device_status(self):
        m = copy.deepcopy(self.matrix)
        m["fields"][0]["device_field_level_status"] = "  "
        with self.assertRaises(ValueError):
            build_views(self.atlas, m)

    def test_rejects_duplicate_ids(self):
        a = copy.deepcopy(self.atlas)
        a["fields"][1]["id"] = a["fields"][0]["id"]
        with self.assertRaises(ValueError):
            build_views(a, self.matrix)

    def test_rejects_nonempty_allowlist_even_with_false_row_flags(self):
        m = copy.deepcopy(self.matrix)
        m["general_android_write_allowlist"] = [m["fields"][0]["id"]]
        with self.assertRaises(ValueError):
            build_views(self.atlas, m)

if __name__ == "__main__":
    unittest.main()
