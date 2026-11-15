"""Synthetic regression tests for the coordinator promotion guard."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_pc1x_promotion_matrix import check

class PromotionConsistencyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = json.loads((ROOT / "evidence/pc1x-editability-promotion-matrix-v1.json").read_text(encoding="utf-8"))
        cls.s = json.loads((ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json").read_text(encoding="utf-8"))

    def test_current_baseline(self):
        self.assertEqual([], check(self.p, self.s))

    def test_reject_missing_field(self):
        p = copy.deepcopy(self.p)
        p["fields"].pop()
        self.assertTrue(check(p, self.s))

    def test_reject_unreviewed_write(self):
        p = copy.deepcopy(self.p)
        p["fields"][0]["android_edit_allowed"] = True
        self.assertTrue(check(p, self.s))

    def test_reject_unknown_gate(self):
        p = copy.deepcopy(self.p)
        p["fields"][0]["gates"].pop(next(iter(p["gate_definitions"])))
        self.assertTrue(check(p, self.s))

    def test_reject_unreviewed_promotion(self):
        p = copy.deepcopy(self.p)
        key = next(iter(p["gate_definitions"]))
        p["fields"][0]["gates"][key] = "verified_in_exact_context"
        self.assertTrue(check(p, self.s))

    def test_reject_nonstring_ids_without_exception(self):
        for bad_id in ([], {}, None, 42, ""):
            with self.subTest(bad_id=bad_id):
                p = copy.deepcopy(self.p)
                p["fields"][0]["id"] = bad_id
                self.assertTrue(check(p, self.s))
                s = copy.deepcopy(self.s)
                s["fields"][0]["id"] = bad_id
                self.assertTrue(check(self.p, s))

    def test_reject_nonobject_roots_without_exception(self):
        self.assertTrue(check([], self.s))
        self.assertTrue(check(self.p, []))

    def test_reject_source_allowlist(self):
        s = copy.deepcopy(self.s)
        s["general_android_write_allowlist"] = [s["fields"][0]["id"]]
        self.assertTrue(check(self.p, s))

if __name__ == "__main__":
    unittest.main()
