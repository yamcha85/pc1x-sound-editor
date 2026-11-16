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

    def test_reject_reordered_fields_with_stale_evidence_pointers(self):
        p = copy.deepcopy(self.p)
        p["fields"][0], p["fields"][1] = p["fields"][1], p["fields"][0]
        self.assertTrue(check(p, self.s))

    def test_reject_stale_source_evidence_pointer(self):
        p = copy.deepcopy(self.p)
        p["fields"][0]["source_evidence"] = "evidence/pc1x-edit-allowlist-matrix-v0.14.json#fields/1"
        self.assertTrue(check(p, self.s))

    def test_reject_wrong_ordinal(self):
        p = copy.deepcopy(self.p)
        p["fields"][0]["ordinal"] = 2
        self.assertTrue(check(p, self.s))

    def test_reject_boolean_ordinals(self):
        # Python treats True == 1, but JSON booleans are not valid ordinals.
        for side in ("source", "promotion"):
            with self.subTest(side=side):
                p = copy.deepcopy(self.p)
                s = copy.deepcopy(self.s)
                (s if side == "source" else p)["fields"][0]["ordinal"] = True
                self.assertTrue(check(p, s))

    def test_reject_source_field_editability(self):
        for key, value in (("edit_allowed_in_android_general", True), ("editing_status", "verified")):
            with self.subTest(key=key):
                s = copy.deepcopy(self.s)
                s["fields"][0][key] = value
                self.assertTrue(check(self.p, s))

    def test_reject_synchronized_truncation(self):
        # Both matrices and counters can agree while silently dropping a field.
        p, s = copy.deepcopy(self.p), copy.deepcopy(self.s)
        p["fields"].pop()
        s["fields"].pop()
        p["candidate_count"] = s["candidate_count"] = 55
        self.assertTrue(check(p, s))

    def test_reject_boolean_candidate_count(self):
        for side in ("source", "promotion"):
            with self.subTest(side=side):
                p, s = copy.deepcopy(self.p), copy.deepcopy(self.s)
                (s if side == "source" else p)["candidate_count"] = True
                self.assertTrue(check(p, s))

    def test_reject_weakened_gate_vocabulary(self):
        p = copy.deepcopy(self.p)
        key = next(iter(p["gate_definitions"]))
        p["gate_definitions"][key]["status_values"] = []
        self.assertTrue(check(p, self.s))

    def test_reject_malformed_gate_status_vocabulary(self):
        for invalid in (["not_independently_proven", 42],
                        ["not_independently_proven", "not_independently_proven"],
                        ["not_independently_proven", ""]):
            with self.subTest(invalid=invalid):
                p = copy.deepcopy(self.p)
                key = next(iter(p["gate_definitions"]))
                p["gate_definitions"][key]["status_values"] = invalid
                self.assertTrue(check(p, self.s))

    def test_reject_coordinated_gate_rename(self):
        # A renamed definition and all 56 field maps must not pass just
        # because the ten keys still agree with one another.
        p = copy.deepcopy(self.p)
        original = "physical_pc1x_test_with_specific_consent"
        replacement = "physical_pc1x_test_without_consent"
        p["gate_definitions"][replacement] = p["gate_definitions"].pop(original)
        for field in p["fields"]:
            field["gates"][replacement] = field["gates"].pop(original)
        self.assertTrue(check(p, self.s))

    def test_reject_nonstring_gate_definition_keys_without_exception(self):
        for invalid in (None, 42, False):
            with self.subTest(invalid=invalid):
                p = copy.deepcopy(self.p)
                key = next(iter(p["gate_definitions"]))
                p["gate_definitions"][invalid] = p["gate_definitions"].pop(key)
                self.assertTrue(check(p, self.s))

    def test_reject_boolean_approval_count(self):
        # JSON false == Python 0, but a boolean is not an approval counter.
        p = copy.deepcopy(self.p)
        p["approved_for_general_edit"] = False
        self.assertTrue(check(p, self.s))

    def test_reject_source_allowlist(self):
        s = copy.deepcopy(self.s)
        s["general_android_write_allowlist"] = [s["fields"][0]["id"]]
        self.assertTrue(check(self.p, s))

if __name__ == "__main__":
    unittest.main()
