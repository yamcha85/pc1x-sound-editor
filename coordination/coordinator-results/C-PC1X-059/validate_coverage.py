#!/usr/bin/env python3
"""Validate PC1X coverage matrix without granting hardware capabilities."""
import json
import sys
from pathlib import Path

EXPECTED = {"program_common", "layer", "keymap", "algorithm_dsp", "filter", "envelope", "lfo", "modulation", "amp", "fx", "controller", "routing", "setup"}
ROOT = Path(__file__).resolve().parents[3]


def load_json(path):
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=unique_object, parse_constant=reject_constant)


def repo_file(ref):
    path = (ROOT / ref).resolve()
    return path.is_relative_to(ROOT) and path.is_file()

def validate(data):
    if not __debug__:
        raise RuntimeError("coverage validation requires Python assertions enabled (no -O/-OO)")
    assert data["schema_version"] == "pc1x-engine-coverage/1"
    assert type(data["candidate_total"]) is int and data["candidate_total"] == 56
    assert type(data["write_verified_total"]) is int and data["write_verified_total"] == 0
    assert data["completeness_denominator"] is None
    for key in ("catalog", "baseline", "audit"):
        assert repo_file(data["source"][key]), f"Unresolved source: {key}"
    assert data["source"]["device_os"] == "1.01 reported; not established from bytes"
    groups = data["families"]
    assert isinstance(groups, list)
    assert {g["id"] for g in groups} == EXPECTED and len(groups) == len(EXPECTED)
    ids = []
    for g in groups:
        assert type(g["candidate_count"]) is int and g["candidate_count"] == len(g["candidate_ids"])
        assert isinstance(g["candidate_ids"], list)
        assert isinstance(g["source_categories"], list)
        assert all(isinstance(category, str) and category for category in g["source_categories"])
        assert g["source_categories"] or not g["candidate_ids"]
        assert type(g["pc1x_os101_write_verified_count"]) is int and g["pc1x_os101_write_verified_count"] == 0
        assert g["access"] == "candidate_read_only_or_unknown"
        assert g["unknown_total"] is True and g["dependencies_verified"] is False
        assert isinstance(g["source_refs"], list) and g["source_refs"]
        assert all(isinstance(x, str) and repo_file(x) for x in g["source_refs"])
        for key in ("evidence_status", "missing_scope"):
            assert isinstance(g[key], str) and g[key].strip()
        assert g["priority"] in ("P0", "P1", "P2")
        ids.extend(g["candidate_ids"])
    assert len(ids) == 56 and len(set(ids)) == 56
    assert all(isinstance(x, str) and x for x in ids)
    return True

def validate_against_catalog(matrix, catalog):
    """Reject stale or misclassified matrix entries against the Android source of truth."""
    validate(matrix)
    registry = catalog["registry"]
    parameters = registry["parameters"]
    assert type(registry["candidate_count"]) is int
    assert registry["candidate_count"] == len(parameters) == matrix["candidate_total"]
    assert type(registry["writable_count"]) is int and registry["writable_count"] == 0
    by_id = {p["id"]: p for p in parameters}
    assert len(by_id) == len(parameters)
    mapped = []
    for family in matrix["families"]:
        categories = set(family["source_categories"])
        for candidate_id in family["candidate_ids"]:
            assert candidate_id in by_id
            assert by_id[candidate_id]["category"] in categories
            mapped.append(candidate_id)
    assert len(mapped) == len(set(mapped)) == len(by_id)
    assert set(mapped) == set(by_id)
    for p in parameters:
        access = p["access"]
        assert access["mode"] == "candidate_read_only"
        assert access["can_stage_edit"] is False
        assert access["can_export_installable"] is False
        assert access["can_transmit"] is False
        constraints = p["value_constraints"]
        for field in ("valid_write_range", "enum_verified_pc1x", "units_verified_pc1x"):
            assert constraints[field] is None
    return True

def catalog_self_test(matrix, catalog):
    """Ensure parity and capability gates reject malicious catalog mutations."""
    import copy
    validate_against_catalog(matrix, catalog)
    mutations = {
        "catalog extra parameter": lambda x: x["registry"]["parameters"].append(copy.deepcopy(x["registry"]["parameters"][0])),
        "catalog writable count": lambda x: x["registry"].update(writable_count=1),
        "catalog stage edit": lambda x: x["registry"]["parameters"][0]["access"].update(can_stage_edit=True),
        "catalog transmit": lambda x: x["registry"]["parameters"][0]["access"].update(can_transmit=True),
        "catalog installable export": lambda x: x["registry"]["parameters"][0]["access"].update(can_export_installable=True),
        "catalog category mismatch": lambda x: x["registry"]["parameters"][0].update(category="unsupported_category"),
        "catalog missing candidate": lambda x: x["registry"]["parameters"].pop(),
        "catalog invented write range": lambda x: x["registry"]["parameters"][0]["value_constraints"].update(valid_write_range=[0, 127]),
        "catalog invented enum": lambda x: x["registry"]["parameters"][0]["value_constraints"].update(enum_verified_pc1x=["A"]),
        "catalog invented units": lambda x: x["registry"]["parameters"][0]["value_constraints"].update(units_verified_pc1x="Hz"),
        "catalog numeric false instead of boolean": lambda x: x["registry"]["parameters"][0]["access"].update(can_transmit=0),
        "catalog boolean writable count": lambda x: x["registry"].update(writable_count=False),
    }
    for label, mutate in mutations.items():
        bad = copy.deepcopy(catalog)
        mutate(bad)
        try:
            validate_against_catalog(matrix, bad)
        except (AssertionError, KeyError):
            continue
        raise AssertionError("unsafe catalog mutation accepted: " + label)
    return len(mutations)

def self_test(data):
    import copy
    validate(data)
    mutations = {
        "write authorization": lambda x: x.update(write_verified_total=1),
        "duplicate family": lambda x: x["families"][1].update(id=x["families"][0]["id"]),
        "candidate count mismatch": lambda x: x["families"][2].update(candidate_count=x["families"][2]["candidate_count"] + 1),
        "verified dependency": lambda x: x["families"][0].update(dependencies_verified=True),
        "missing categories for nonempty family": lambda x: next(g for g in x["families"] if g["candidate_ids"]).update(source_categories=[]),
        "boolean candidate count": lambda x: next(g for g in x["families"] if g["candidate_count"] == 0).update(candidate_count=False),
        "boolean global candidate total": lambda x: x.update(candidate_total=True),
        "boolean global write count": lambda x: x.update(write_verified_total=False),
        "missing evidence file": lambda x: x["families"][0].update(source_refs=["missing.md"]),
        "wrong source OS": lambda x: x["source"].update(device_os="2.02"),
    }
    for label, mutate in mutations.items():
        bad = copy.deepcopy(data)
        mutate(bad)
        try:
            validate(bad)
        except (AssertionError, KeyError):
            continue
        raise AssertionError("unsafe mutation accepted: " + label)
    return len(mutations)

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or len(args) > 3:
        raise SystemExit("usage: validate_coverage.py MATRIX.json [--self-test] [CATALOG.json]")
    matrix_path = args.pop(0)
    run_self_test = "--self-test" in args
    args = [a for a in args if a != "--self-test"]
    if len(args) > 1 or (len(args) == 1 and args[0].startswith("--")):
        raise SystemExit("invalid catalog path or option")
    data = load_json(matrix_path)
    validate(data)
    catalog_negative_count = 0
    if args:
        catalog = load_json(args[0])
        validate_against_catalog(data, catalog)
        if run_self_test:
            catalog_negative_count = catalog_self_test(data, catalog)
    if run_self_test:
        count = self_test(data)
        print(f"PASS: baseline, {count} matrix negative mutations, {catalog_negative_count} catalog negative mutations, catalog parity={bool(args)}")
    else:
        print(f"PASS: 56 unique candidates, 13 families, zero writable, catalog parity={bool(args)}")
