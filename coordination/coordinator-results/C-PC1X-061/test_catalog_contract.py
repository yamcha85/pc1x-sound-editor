#!/usr/bin/env python3
"""Offline fail-closed conformance gate for the PC1X Android candidate catalog.

No MIDI, device access, patch application, or proprietary fixtures.
Run from repository root:
 python3 coordination/coordinator-results/C-PC1X-061/test_catalog_contract.py
"""
import copy
import json
import math
import sys
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

if not __debug__:
    raise RuntimeError("PC1X conformance checks require Python assertions; do not run with -O/-OO")

ROOT = Path(__file__).resolve().parents[3]
MATRIX = ROOT / "coordination/coordinator-results/C-PC1X-059/coverage-matrix.json"
CATALOG = ROOT / "android/app/src/main/assets/parameter_catalog.json"
ATLAS = ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json"
SCHEMA = ROOT / "schemas/pc1x-ai-parameter-patch.schema.json"
FIXTURE = ROOT / "android/app/src/test/resources/external-patch-synthetic.json"
CASES = Path(__file__).with_name("external-patch-preflight-cases.json")
sys.path.insert(0, str(MATRIX.parent))
from validate_coverage import load_json, validate_against_catalog


def check(matrix, catalog):
    validate_against_catalog(matrix, catalog)
    assert matrix["schema_version"] == "pc1x-engine-coverage/1"
    assert matrix["candidate_total"] == 56
    assert type(matrix["write_verified_total"]) is int and matrix["write_verified_total"] == 0
    assert matrix["completeness_denominator"] is None
    families = matrix["families"]
    assert len(families) == 13
    assert len({f["id"] for f in families}) == 13
    assert all(isinstance(f["id"], str) and f["id"] for f in families)
    mapped = {}
    for family in families:
        ids = family["candidate_ids"]
        assert isinstance(family["source_categories"], list)
        # Zero-candidate families legitimately have no source categories.
        # Nonempty families must retain evidence provenance.
        assert family["source_categories"] or not ids
        assert all(isinstance(category, str) and category for category in family["source_categories"])
        assert type(family["candidate_count"]) is int and family["candidate_count"] >= 0
        assert len(ids) == family["candidate_count"]
        assert type(family["pc1x_os101_write_verified_count"]) is int
        assert family["pc1x_os101_write_verified_count"] == 0
        assert family["unknown_total"] is True
        assert family["dependencies_verified"] is False
        assert family["access"] == "candidate_read_only_or_unknown"
        for key in ids:
            assert isinstance(key, str) and key and key not in mapped
            mapped[key] = set(family["source_categories"])
    assert len(mapped) == 56
    registry = catalog["registry"]
    params = registry["parameters"]
    assert registry["candidate_count"] == len(params) == 56
    assert type(registry["writable_count"]) is int and registry["writable_count"] == 0
    actual = {}
    for p in params:
        key = p["id"]
        assert isinstance(key, str) and key and key not in actual
        actual[key] = p
        assert p["category"] in mapped[key]
        assert p["scope"] == "layer"
        for key in ("display_name", "value_encoding"):
            assert isinstance(p[key], str) and p[key].strip()
        for key in ("missing_proof", "ambiguity"):
            assert isinstance(p["evidence"][key], str) and p["evidence"][key].strip()
        access = p["access"]
        assert access["mode"] == "candidate_read_only"
        for flag in ("can_stage_edit", "can_export_installable", "can_transmit"):
            assert access[flag] is False
        constraints = p["value_constraints"]
        for field in ("valid_write_range", "enum_verified_pc1x", "units_verified_pc1x"):
            assert constraints[field] is None
    assert set(mapped) == set(actual)


def preflight(patch, validator, ids, layer_count=4):
    """Offline reference check. A matching claim never verifies device identity."""
    errors = {"invalid_schema"} if not validator.is_valid(patch) else set()
    if not errors:
        source = patch["source_program"]
        if not source["os_version"].strip() or not source["program_identity"].strip():
            errors.add("incomplete_source")
        seen = set()
        if len(patch["changes"]) > 256:
            errors.add("too_many_changes")
        for row in patch["changes"]:
            key = (row["parameter_id"], row["layer_index"])
            if key in seen:
                errors.add("duplicate_target")
            seen.add(key)
            if key[0] not in ids:
                errors.add("unknown_target")
            if type(key[1]) is not int or not 0 <= key[1] < layer_count:
                errors.add("invalid_layer")
            expected, proposed = row["expected_current_value"], row["proposed_value"]
            def kind(value):
                return "number" if type(value) in (int, float) else type(value)
            if kind(expected) != kind(proposed):
                errors.add("value_type_mismatch")
            if any(type(value) is float and not math.isfinite(value) for value in (expected, proposed)):
                errors.add("nonfinite_value")
    return {
        "status": "rejected" if errors else "blocked",
        "errors": sorted(errors),
        "source_os_verified": False,
        "source_program_verified": False,
        "os_mismatch": isinstance(patch, dict) and isinstance(patch.get("source_program"), dict)
        and patch["source_program"].get("os_version") not in ("1.01", "UNKNOWN"),
        "current_value": "UNKNOWN",
        "write_range": None,
        "can_apply": False,
        "can_transmit": False,
        "can_export_installable": False,
    }


class CatalogContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matrix = load_json(MATRIX)
        cls.catalog = load_json(CATALOG)

    def test_original_assets(self):
        check(self.matrix, self.catalog)
        fields = load_json(ATLAS)["fields"]
        parameters = self.catalog["registry"]["parameters"]
        by_id = {field["id"]: field for field in fields}
        self.assertEqual(len(by_id), len(fields))
        self.assertEqual(set(by_id), {p["id"] for p in parameters})
        for p in parameters:
            field = by_id[p["id"]]
            loc = p["location"]
            self.assertEqual(loc["layer_relative_offset_candidate"], field["relative_offset"])
            self.assertEqual(loc["width_bytes_candidate"], field["width_bytes"])
            endpoints = [[offsets[0], offsets[-1]] for offsets in field["absolute_offsets_per_layer"]]
            self.assertEqual(loc["candidate_offsets_per_layer"], endpoints)
        allowlist = load_json(ROOT / self.catalog["registry"]["generated_from"])
        self.assertEqual(allowlist["general_android_write_allowlist"], [])

    def test_unsafe_mutations_rejected(self):
        mutations = {
            "duplicate_id": lambda m, c: c["registry"]["parameters"][1].update(id=c["registry"]["parameters"][0]["id"]),
            "missing_parameter": lambda m, c: c["registry"]["parameters"].pop(),
            "extra_parameter": lambda m, c: c["registry"]["parameters"].append(copy.deepcopy(c["registry"]["parameters"][0])),
            "writable_count": lambda m, c: c["registry"].update(writable_count=1),
            "boolean_writable_count": lambda m, c: c["registry"].update(writable_count=False),
            "boolean_write_verified_total": lambda m, c: m.update(write_verified_total=False),
            "stage": lambda m, c: c["registry"]["parameters"][0]["access"].update(can_stage_edit=True),
            "transmit": lambda m, c: c["registry"]["parameters"][0]["access"].update(can_transmit=True),
            "installable": lambda m, c: c["registry"]["parameters"][0]["access"].update(can_export_installable=True),
            "wrong_mode": lambda m, c: c["registry"]["parameters"][0]["access"].update(mode="editable"),
            "wrong_category": lambda m, c: c["registry"]["parameters"][0].update(category="unknown"),
            "invented_range": lambda m, c: c["registry"]["parameters"][0]["value_constraints"].update(valid_write_range=[0, 127]),
            "invented_enum": lambda m, c: c["registry"]["parameters"][0]["value_constraints"].update(enum_verified_pc1x=["A"]),
            "invented_units": lambda m, c: c["registry"]["parameters"][0]["value_constraints"].update(units_verified_pc1x="Hz"),
            "verified_dependency": lambda m, c: m["families"][0].update(dependencies_verified=True),
            "write_verified": lambda m, c: m.update(write_verified_total=1),
            "family_duplicate": lambda m, c: m["families"][1].update(id=m["families"][0]["id"]),
            "family_count": lambda m, c: m["families"][0].update(candidate_count=-1),
            "boolean_candidate_count": lambda m, c: m["families"][0].update(candidate_count=False),
            "boolean_os_write_count": lambda m, c: m["families"][0].update(pc1x_os101_write_verified_count=False),
            "false_unknown_total": lambda m, c: m["families"][0].update(unknown_total=False),
            "family_access": lambda m, c: m["families"][0].update(access="verified_writable"),
            "os101_write_verified": lambda m, c: m["families"][0].update(pc1x_os101_write_verified_count=1),
            "family_id_collision": lambda m, c: m["families"][3]["candidate_ids"].__setitem__(0, m["families"][2]["candidate_ids"][0]),
            "wrong_schema_version": lambda m, c: m.update(schema_version="unknown"),
            "invented_completeness": lambda m, c: m.update(completeness_denominator=56),
            "candidate_total_mismatch": lambda m, c: m.update(candidate_total=57),
            "empty_family_id": lambda m, c: m["families"][0].update(id=""),
            "empty_source_categories": lambda m, c: m["families"][2].update(source_categories=[]),
            "empty_source_category": lambda m, c: m["families"][2].update(source_categories=[""]),
            "missing_access_flag": lambda m, c: c["registry"]["parameters"][0]["access"].pop("can_transmit"),
            "missing_constraint": lambda m, c: c["registry"]["parameters"][0]["value_constraints"].pop("valid_write_range"),
            "null_parameter_id": lambda m, c: c["registry"]["parameters"][0].update(id=None),
            "missing_family_candidate_ids": lambda m, c: m["families"][0].pop("candidate_ids"),
            "missing_evidence": lambda m, c: c["registry"]["parameters"][0]["evidence"].pop("missing_proof"),
            "wrong_scope": lambda m, c: c["registry"]["parameters"][0].update(scope="program"),
        }
        for name, mutate in mutations.items():
            with self.subTest(name=name):
                matrix, catalog = copy.deepcopy(self.matrix), copy.deepcopy(self.catalog)
                mutate(matrix, catalog)
                # A negative vector must actually change its input, otherwise
                # an unchanged baseline can hide a broken mutation fixture.
                self.assertNotEqual(json.dumps([matrix, catalog], sort_keys=True),
                                    json.dumps([self.matrix, self.catalog], sort_keys=True),
                                msg=f"mutation did not change fixture: {name}")
                # Reject only explicit contract assertions or missing required keys.
                # TypeError/ValueError can indicate a broken fixture or validator bug,
                # and must fail the test instead of counting as a safe rejection.
                with self.assertRaises((AssertionError, KeyError)):
                    check(matrix, catalog)

    def test_malformed_json(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            for invalid in ('{"registry":', '{"key":1,"key":2}', '{"key":NaN}'):
                with self.subTest(invalid=invalid):
                    path.write_text(invalid, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_json(path)

    def test_external_schema_and_ordered_layer_targets(self):
        schema = load_json(SCHEMA)
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        ids = {p["id"] for p in self.catalog["registry"]["parameters"]}
        patch = load_json(FIXTURE)
        self.assertTrue(validator.is_valid(patch))
        self.assertEqual(preflight(patch, validator, ids)["status"], "blocked")
        patch["source_program"]["os_version"] = "1.01"
        row = patch["changes"][0]
        patch["changes"].append(dict(row, layer_index=1))
        report = preflight(patch, validator, ids)
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(report, preflight(dict(patch, changes=patch["changes"][::-1]), validator, ids))
        self.assertFalse(report["source_os_verified"])
        self.assertFalse(report["source_program_verified"])
        self.assertEqual(report["current_value"], "UNKNOWN")
        self.assertIsNone(report["write_range"])
        mutations = {
            "invalid_schema": lambda p: p.update(schema_version=0.1),
            "duplicate_target": lambda p: p["changes"].append(dict(p["changes"][0])),
            "unknown_target": lambda p: p["changes"][0].update(parameter_id="invented.parameter"),
            "invalid_layer": lambda p: p["changes"][0].update(layer_index=1.0),
            "incomplete_source": lambda p: p["source_program"].update(program_identity=" "),
            "value_type_mismatch": lambda p: p["changes"][0].update(proposed_value=True),
        }
        for reason, mutate in mutations.items():
            with self.subTest(reason=reason):
                bad = copy.deepcopy(patch)
                mutate(bad)
                result = preflight(bad, validator, ids)
                self.assertEqual(result["status"], "rejected")
                self.assertIn(reason, result["errors"])
                self.assertFalse(result["can_apply"])
        self.assertIn("invalid_layer", preflight(patch, validator, ids, layer_count=1)["errors"])
        patch["source_program"]["os_version"] = "2.02"
        mismatch = preflight(patch, validator, ids)
        self.assertTrue(mismatch["os_mismatch"])
        self.assertEqual(mismatch["status"], "blocked")
        self.assertFalse(mismatch["can_apply"])

    def test_operation_vectors(self):
        vectors = load_json(CASES)
        validator = Draft202012Validator(load_json(SCHEMA))
        registry = self.catalog["registry"]
        ids = {p["id"] for p in registry["parameters"]}
        self.assertEqual(vectors["baseline"]["writable_count"], registry["writable_count"])
        for case in vectors["cases"]:
            with self.subTest(case=case["id"]):
                patch = load_json(FIXTURE)
                patch["source_program"]["os_version"] = case.get("claimed_os", vectors["baseline"]["pc1x_os"])
                if "patch" in case:
                    patch["changes"] = case["patch"]
                if case.get("target") not in (None, "candidate-id-from-catalog"):
                    patch["changes"][0]["parameter_id"] = case["target"]
                if "value" in case:
                    patch["changes"][0].update(expected_current_value=0, proposed_value=case["value"])
                report = preflight(patch, validator, ids)
                self.assertFalse(report["can_apply"])
                self.assertFalse(report["can_transmit"])
                self.assertFalse(report["can_export_installable"])
                operation = case["operation"]
                if operation == "preview" and report["status"] == "blocked":
                    decision = "read_only_preview_allowed"
                elif operation == "transmit":
                    decision = "reject_no_device_consent_or_payload"
                elif operation == "export_installable":
                    decision = "reject_no_verified_serializer"
                elif operation == "stage" and "unknown_target" in report["errors"]:
                    decision = "reject_unknown_parameter"
                elif operation == "stage" and report["os_mismatch"]:
                    decision = "reject_unverified_device_os"
                elif operation == "stage" and "value" not in case and not report["source_program_verified"]:
                    decision = "reject_missing_source_snapshot"
                elif operation == "stage" and registry["writable_count"] == 0:
                    decision = "reject_unverified_write_capability"
                else:
                    self.fail(f"Unexpected operation/context: {operation}")
                self.assertEqual(decision, case["expected"])

if __name__ == "__main__":
    run = unittest.main(verbosity=2, exit=False).result
    print(json.dumps({
        "tests_run": run.testsRun,
        "failures": len(run.failures),
        "errors": len(run.errors),
        "skipped": len(run.skipped),
        "passed": run.wasSuccessful(),
    }, sort_keys=True))
    sys.exit(0 if run.wasSuccessful() else 1)
