"""Fail-closed validation of third-party AI patch proposals for PC1X."""
import copy
import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from validate_pc1x_parameter_patch import validate_patch
from build_pc1x_parameter_registry import create_registry
MATRIX = json.loads((ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json").read_text())
REGISTRY = create_registry(MATRIX)
SHA = "0" * 64

def sample():
    return {"schema_version": "0.1", "instrument": "Kurzweil PC1X internal sound engine",
            "mode": "dry_run",
            "source_program": {"os_version": "1.01", "program_identity": "Synthetic test only", "sha256": SHA},
            "changes": [{"parameter_id": "keymap_id_candidate", "layer_index": 0,
                         "expected_current_value": "00AE", "proposed_value": "00B1"}]}

def issue_codes(out, idx=0):
    return [x["code"] for x in out["changes"][idx]["issues"]]

class PatchValidatorTest(unittest.TestCase):
    def test_valid_shape_still_blocks_all_unverified_edits(self):
        result = validate_patch(sample(), registry=REGISTRY,
                                snapshot_hash=SHA, observed_values={("keymap_id_candidate", 0): "00AE"})
        self.assertFalse(result["can_apply"])
        self.assertEqual(result["status"], "blocked")
        self.assertTrue(result["source_snapshot_verified_for_comparison"])
        self.assertIn("not_editable", issue_codes(result))
        self.assertIn("no_verified_value_range", issue_codes(result))

    def test_hash_mismatch_detected(self):
        out = validate_patch(sample(), registry=REGISTRY, snapshot_hash="1"*64)
        self.assertIn("source_hash_mismatch", [x["code"] for x in out["issues"]])
        self.assertFalse(out["can_apply"])

    def test_unverified_source_without_snapshot_rejected(self):
        out = validate_patch(sample(), registry=REGISTRY)
        self.assertIn("unverified_source_snapshot", [x["code"] for x in out["issues"]])

    def test_unknown_field_and_raw_byte_operation_rejected(self):
        p = sample()
        p["changes"][0]["parameter_id"] = "not_a_parameter"
        p["changes"][0]["raw_offset"] = 474
        out = validate_patch(p, registry=REGISTRY)
        self.assertIn("unknown_parameter", issue_codes(out))
        self.assertIn("unexpected_change_keys", issue_codes(out))

    def test_non_string_parameter_ids_are_structurally_rejected(self):
        for pid in ([], {}, ["keymap_id_candidate"], {"id": "keymap_id_candidate"}, None, True, 1):
            with self.subTest(pid=pid):
                p = sample()
                p["changes"][0]["parameter_id"] = pid
                out = validate_patch(p, registry=REGISTRY)
                self.assertFalse(out["can_apply"])
                self.assertIn("invalid_parameter_id", issue_codes(out))
                self.assertIsNone(out["changes"][0]["parameter_id"])

    def test_wrong_model_or_requested_write_mode_does_not_escalate(self):
        p = sample()
        p["instrument"] = "External software synth"
        p["mode"] = "apply_device"
        out = validate_patch(p, registry=REGISTRY)
        self.assertIn("wrong_instrument", [x["code"] for x in out["issues"]])
        self.assertIn("non_dry_run", [x["code"] for x in out["issues"]])
        self.assertFalse(out["can_apply"])

    def test_duplicate_layer_target_rejected(self):
        p = sample()
        p["changes"].append(copy.deepcopy(p["changes"][0]))
        out = validate_patch(p, registry=REGISTRY)
        self.assertIn("duplicate_target", issue_codes(out, 1))

    def test_type_mismatch_bool_and_nonfinite_float(self):
        p = sample()
        p["changes"][0]["proposed_value"] = True
        self.assertIn("type_mismatch", issue_codes(validate_patch(p, registry=REGISTRY)))
        p["changes"][0]["proposed_value"] = math.nan
        self.assertIn("invalid_value", issue_codes(validate_patch(p, registry=REGISTRY)))

    def test_invalid_index_and_precondition_mismatch(self):
        p = sample()
        p["changes"][0]["layer_index"] = 4
        out = validate_patch(p, registry=REGISTRY)
        self.assertIn("invalid_layer", issue_codes(out))
        p["changes"][0]["layer_index"] = 0
        out = validate_patch(p, registry=REGISTRY, observed_values={("keymap_id_candidate", 0): "DEAD"})
        self.assertIn("expected_value_mismatch", issue_codes(out))

    def test_empty_or_invalid_patch_not_applied(self):
        out = validate_patch({"unexpected": 5}, registry=REGISTRY)
        self.assertFalse(out["can_apply"])
        self.assertIn("invalid_changes", [x["code"] for x in out["issues"]])
        p = sample()
        p["changes"] = []
        out = validate_patch(p, registry=REGISTRY)
        self.assertFalse(out["can_apply"])
        self.assertIn("no_changes", [x["code"] for x in out["issues"]])

if __name__ == "__main__":
    unittest.main()
