import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "sound-recipe-preflight-report-v0.1.json"


def valid_report():
    return {
        "schema_version": "0.1",
        "report_kind": "sound_recipe_preflight",
        "status": "research_only_blocked",
        "input_schema_version": "0.2",
        "decision": "blocked_read_only",
        "can_apply": False,
        "diff_status": "not_performed",
        "raw_bytes_included": False,
        "notice": "Diagnostic preflight only; no values or raw bytes.",
        "errors": [],
        "frame_binding": {
            "status": "MATCHED_FRAME_BYTES_ONLY",
            "source_layer_count_claim": 2,
            "local_snapshot_layer_count": 2,
            "scope": "byte_identity_only",
        },
        "parameters": [
            {
                "id": "candidate.filter",
                "layer_index_claim": 1,
                "catalog_mapping": "candidate_read_only",
                "evidence_status_claim": "hypothesis",
                "raw_reference_status": "BOUND_CANDIDATE_RAW_LAYER",
                "raw_reference_layers": [2],
                "proof_needed": "Independent semantic and write-scope evidence.",
                "decision": "blocked_read_only",
                "blocking_reasons": [
                    "PARAMETER_SEMANTICS_UNKNOWN",
                    "CURRENT_SEMANTIC_VALUE_UNKNOWN",
                    "EDIT_DOMAIN_UNKNOWN",
                    "WRITE_CAPABILITY_UNVERIFIED",
                    "RAW_REFERENCE_NOT_SEMANTIC_VALUE",
                ],
            }
        ],
    }


def invalid_report():
    return {
        "schema_version": "0.1",
        "report_kind": "sound_recipe_preflight",
        "status": "invalid_input",
        "input_schema_version": None,
        "decision": "blocked_read_only",
        "can_apply": False,
        "diff_status": "not_performed",
        "raw_bytes_included": False,
        "notice": "Diagnostic preflight only.",
        "errors": ["Invalid JSON recipe"],
        "frame_binding": {
            "status": "NOT_EVALUATED",
            "source_layer_count_claim": None,
            "local_snapshot_layer_count": None,
            "scope": "unverified_or_not_bound",
        },
        "parameters": [],
    }


class SoundRecipePreflightReportSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)

    def test_valid_blocked_v02_report_with_byte_identity_scope(self):
        self.assertEqual(list(self.validator.iter_errors(valid_report())), [])

    def test_invalid_input_report_has_no_parameter_rows(self):
        self.assertEqual(list(self.validator.iter_errors(invalid_report())), [])

    def test_apply_diff_raw_values_and_unknown_properties_are_rejected(self):
        for field, value in (
            ("can_apply", True),
            ("diff_status", "computed"),
            ("raw_bytes_included", True),
            ("proposed_value", 42),
            ("raw_bytes", "00"),
            ("source_frame_sha256", "a" * 64),
        ):
            with self.subTest(field=field):
                report = valid_report()
                report[field] = value
                self.assertTrue(list(self.validator.iter_errors(report)))

    def test_invalid_report_cannot_contain_parameter_rows_or_claims(self):
        report = invalid_report()
        report["parameters"] = [valid_report()["parameters"][0]]
        self.assertTrue(list(self.validator.iter_errors(report)))
        report = invalid_report()
        report["input_schema_version"] = "0.1"
        self.assertTrue(list(self.validator.iter_errors(report)))

    def test_parameter_rows_reject_raw_offsets_and_invalid_layer_status(self):
        for mutation in (
            lambda row: row.update({"body_offsets": [12]}),
            lambda row: row.update({"bytes_hex": "00"}),
            lambda row: row.update({"raw_reference_layers": [0]}),
            lambda row: row.update({"raw_reference_status": "CURRENT_VALUE"}),
            lambda row: row.update({"decision": "editable"}),
        ):
            with self.subTest(mutation=mutation):
                report = valid_report()
                mutation(report["parameters"][0])
                self.assertTrue(list(self.validator.iter_errors(report)))


if __name__ == "__main__":
    unittest.main()
