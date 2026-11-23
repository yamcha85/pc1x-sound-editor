#!/usr/bin/env python3
"""Offline fail-closed conformance gate for the PC1X Android candidate catalog.

No MIDI, device access, patch application, or proprietary fixtures.
Run from repository root:
 python3 coordination/coordinator-results/C-PC1X-061/test_catalog_contract.py
"""
import copy
import json
import unittest
from pathlib import Path

if not __debug__:
    raise RuntimeError("PC1X conformance checks require Python assertions; do not run with -O/-OO")

ROOT = Path(__file__).resolve().parents[3]
MATRIX = ROOT / "coordination/coordinator-results/C-PC1X-059/coverage-matrix.json"
CATALOG = ROOT / "android/app/src/main/assets/parameter_catalog.json"


def check(matrix, catalog):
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
        access = p["access"]
        assert access["mode"] == "candidate_read_only"
        for flag in ("can_stage_edit", "can_export_installable", "can_transmit"):
            assert access[flag] is False
        constraints = p["value_constraints"]
        for field in ("valid_write_range", "enum_verified_pc1x", "units_verified_pc1x"):
            assert constraints[field] is None
    assert set(mapped) == set(actual)


class CatalogContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
        cls.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))

    def test_original_assets(self):
        check(self.matrix, self.catalog)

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
        }
        for name, mutate in mutations.items():
            with self.subTest(name=name):
                matrix, catalog = copy.deepcopy(self.matrix), copy.deepcopy(self.catalog)
                mutate(matrix, catalog)
                # A negative vector must actually change its input, otherwise
                # an unchanged baseline can hide a broken mutation fixture.
                self.assertTrue(matrix != self.matrix or catalog != self.catalog,
                                msg=f"mutation did not change fixture: {name}")
                # Reject only explicit contract assertions or missing required keys.
                # TypeError/ValueError can indicate a broken fixture or validator bug,
                # and must fail the test instead of counting as a safe rejection.
                with self.assertRaises((AssertionError, KeyError)):
                    check(matrix, catalog)

    def test_malformed_json(self):
        with self.assertRaises(json.JSONDecodeError):
            json.loads('{"registry":')

if __name__ == "__main__":
    unittest.main(verbosity=2)
