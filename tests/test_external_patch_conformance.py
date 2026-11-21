"""Offline conformance regression for external-AI PC1X patches (C-PC1X-011).

These tests intentionally assert the CURRENT validator contract, not aspirational
error names. No device access, MIDI, SysEx, or proprietary fixtures.
"""
import copy
import json
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from validate_pc1x_parameter_patch import validate_patch

HASH = "a" * 64
PID = "synthetic.layer.filter"
REGISTRY = {"parameters": [{
    "id": PID,
    "access": {"mode": "candidate", "can_stage_edit": False},
    "value_constraints": {"valid_write_range": None},
}]}


def patch():
    return {
        "schema_version": "0.1",
        "instrument": "Kurzweil PC1X internal sound engine",
        "mode": "dry_run",
        "source_program": {"os_version": "1.01", "program_identity": "synthetic", "sha256": HASH},
        "changes": [{
            "parameter_id": PID, "layer_index": 0,
            "expected_current_value": 1, "proposed_value": 2,
        }],
    }


def check(p, observed=None):
    return validate_patch(p, registry=REGISTRY, snapshot_hash=HASH,
                          observed_values={(PID, 0): 1} if observed is None else observed)


def codes(result):
    return {issue["code"] for issue in result["issues"]} | {
        issue["code"] for change in result["changes"] for issue in change["issues"]
    }


class ExternalPatchConformance(unittest.TestCase):
    def test_ext01_empty_patch_is_rejected_not_noop(self):
        p = patch(); p["changes"] = []
        r = check(p)
        self.assertFalse(r["can_apply"])
        self.assertIn("no_changes", codes(r))

    def test_ext02_unknown_parameter(self):
        p = patch(); p["changes"][0]["parameter_id"] = "missing"
        self.assertIn("unknown_parameter", codes(check(p)))

    def test_ext03_duplicate_target(self):
        p = patch(); p["changes"].append(copy.deepcopy(p["changes"][0]))
        self.assertIn("duplicate_target", codes(check(p)))

    def test_ext04_candidate_not_editable(self):
        self.assertIn("not_editable", codes(check(patch())))

    def test_ext05_boolean_integer_mismatch(self):
        p = patch(); p["changes"][0]["proposed_value"] = True
        self.assertIn("type_mismatch", codes(check(p)))

    def test_ext06_invalid_nonfinite_value(self):
        p = patch(); p["changes"][0]["proposed_value"] = float("inf")
        self.assertIn("invalid_value", codes(check(p)))

    def test_ext07_os_is_unverified(self):
        self.assertIn("os_unverified", codes(check(patch())))

    def test_ext08_precondition_mismatch(self):
        self.assertIn("expected_value_mismatch", codes(check(patch(), observed={(PID, 0): 9})))

    def test_ext09_raw_offset_rejected(self):
        p = patch(); p["changes"][0]["raw_offset"] = 227
        self.assertIn("unexpected_change_keys", codes(check(p)))

    def test_ext10_apply_operation_rejected(self):
        p = patch(); p["mode"] = "apply"
        self.assertIn("non_dry_run", codes(check(p)))

    def test_ext11_mixed_patch_never_applies(self):
        p = patch(); p["changes"].append({
            "parameter_id": "unknown", "layer_index": 1,
            "expected_current_value": 1, "proposed_value": 2,
        })
        r = check(p)
        self.assertFalse(r["can_apply"])
        self.assertTrue(all(c["status"] == "blocked" for c in r["changes"]))

    def test_ext12_malformed_json_cli_fails_closed(self):
        script = Path(__file__).resolve().parents[1] / "tools" / "validate_pc1x_parameter_patch.py"
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "invalid.json"
            target.write_text('{"changes": [}', encoding="utf-8")
            process = subprocess.run([sys.executable, str(script), str(target)],
                                     capture_output=True, text=True, timeout=15)
        self.assertEqual(process.returncode, 2)
        result = json.loads(process.stdout)
        self.assertFalse(result["can_apply"])
        self.assertEqual(result["status"], "invalid")
        self.assertIn("invalid_json", codes(result))

    def test_ext12_nonobject_rejected_without_crash(self):
        r = check(["not a patch"])
        self.assertEqual(r["status"], "invalid")
        self.assertIn("invalid_object", codes(r))


    def test_ext12_excessive_json_depth_cli_fails_closed(self):
        script = Path(__file__).resolve().parents[1] / "tools" / "validate_pc1x_parameter_patch.py"
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "too_deep.json"
            target.write_text("[" * 2000 + "0" + "]" * 2000, encoding="utf-8")
            process = subprocess.run([sys.executable, str(script), str(target)],
                                     capture_output=True, text=True, timeout=15)
        self.assertEqual(process.returncode, 2)
        self.assertFalse(process.stderr.strip(), process.stderr)
        result = json.loads(process.stdout)
        self.assertFalse(result["can_apply"])
        self.assertIn("invalid_json", codes(result))

    def test_ext12_brackets_inside_json_strings_do_not_count_as_nesting(self):
        script = Path(__file__).resolve().parents[1] / "tools" / "validate_pc1x_parameter_patch.py"
        value = patch(); value["notes"] = "[" * 2000 + "]" * 2000
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "brackets_in_string.json"
            target.write_text(json.dumps(value), encoding="utf-8")
            process = subprocess.run([sys.executable, str(script), str(target)],
                                     capture_output=True, text=True, timeout=15)
        self.assertEqual(process.returncode, 0, process.stderr)
        result = json.loads(process.stdout)
        self.assertFalse(result["can_apply"])
        self.assertEqual(result["status"], "blocked")

    def test_ext12_invalid_utf8_cli_fails_closed(self):
        script = Path(__file__).resolve().parents[1] / "tools" / "validate_pc1x_parameter_patch.py"
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "bad_utf8.json"
            target.write_bytes(b'{"notes":"\\xff"}'.replace(b'\\xff', bytes([255])))
            process = subprocess.run([sys.executable, str(script), str(target)],
                                     capture_output=True, text=True, timeout=15)
        self.assertEqual(process.returncode, 2)
        result = json.loads(process.stdout)
        self.assertFalse(result["can_apply"])
        self.assertIn("invalid_json", codes(result))


if __name__ == "__main__":
    unittest.main()
