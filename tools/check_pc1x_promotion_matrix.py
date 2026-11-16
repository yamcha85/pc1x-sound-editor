#!/usr/bin/env python3
"""Offline fail-closed consistency audit of PC1X candidate editability evidence.

This tool cannot grant permissions, validate hardware, or serialize Program data.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMOTION = ROOT / "evidence/pc1x-editability-promotion-matrix-v1.json"
SOURCE = ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json"

def check(promotion, source):
    errors = []
    if not isinstance(promotion, dict) or not isinstance(source, dict):
        return ["promotion and source must be objects"]
    fields = promotion.get("fields")
    source_fields = source.get("fields")
    definitions = promotion.get("gate_definitions")
    if not isinstance(fields, list) or not isinstance(source_fields, list):
        return ["fields must be arrays"]
    if not isinstance(definitions, dict) or len(definitions) != 10:
        return ["exactly ten gate definitions required"]
    if any(not isinstance(key, str) or not key for key in definitions):
        return ["gate definition keys must be nonempty strings"]
    gates = set(definitions)
    expected_gates = {
        "identity_and_context",
        "pc1x_os_version_and_program_provenance",
        "layer_algorithm_and_dependency_mapping",
        "typed_value_units_and_full_domain",
        "raw_width_endian_mask_and_shared_bits",
        "codec_decode_encode_roundtrip_on_authorized_fixture",
        "pc1x_semantic_effect_confirmed",
        "bounded_write_and_neighbor_preservation",
        "backup_restore_and_rollback_verified",
        "physical_pc1x_test_with_specific_consent",
    }
    if gates != expected_gates:
        errors.append("gate identities differ from the reviewed ten-gate baseline")
    # Evidence gates are security boundaries: reject malformed or silently
    # weakened definitions, including removed allowed-status vocabulary.
    for key, definition in definitions.items():
        if not isinstance(definition, dict):
            continue
        values = definition.get("status_values")
        if (not isinstance(values, list) or not values or
                any(not isinstance(value, str) or not value for value in values) or
                len(values) != len(set(values)) or
                "not_independently_proven" not in values):
            errors.append("invalid gate status vocabulary: " + key)
    for key, definition in definitions.items():
        if not isinstance(definition, dict) or definition.get("required") is not True:
            errors.append("missing required gate: " + key)
    source_ids = [f.get("id") for f in source_fields if isinstance(f, dict)]
    promotion_ids = [f.get("id") for f in fields if isinstance(f, dict)]
    if any(not isinstance(x, str) or not x.strip() for x in source_ids + promotion_ids):
        return ["field IDs must be nonempty strings"]
    if len(source_ids) != len(source_fields) or len(promotion_ids) != len(fields):
        errors.append("invalid field entry")
    if len(source_ids) != len(set(source_ids)) or len(promotion_ids) != len(set(promotion_ids)):
        errors.append("duplicate field ID")
    if set(source_ids) != set(promotion_ids):
        errors.append("source/promotion field IDs differ")
    if source_ids != promotion_ids:
        errors.append("source/promotion field ordering differs; evidence pointers may be stale")
    for index, (source_field, promotion_field) in enumerate(zip(source_fields, fields)):
        if not isinstance(source_field, dict) or not isinstance(promotion_field, dict):
            continue
        if any(type(entry.get("ordinal")) is not int or entry["ordinal"] != index + 1 for entry in (source_field, promotion_field)):
            errors.append("field ordinal mismatch at index " + str(index))
        if promotion_field.get("source_evidence") != "evidence/pc1x-edit-allowlist-matrix-v0.14.json#fields/" + str(index):
            errors.append("stale source evidence pointer at index " + str(index))
    # Pin this version of the guard to the documented 56-field baseline. Two
    # simultaneously truncated matrices must never validate one another.
    if len(fields) != 56 or len(source_fields) != 56:
        errors.append("expected exactly 56 candidate fields")
    if any(type(document.get("candidate_count")) is not int or document["candidate_count"] != 56
           for document in (promotion, source)):
        errors.append("candidate_count must be integer 56")
    if len(fields) != len(source_fields) or len(fields) != promotion.get("candidate_count") or len(fields) != source.get("candidate_count"):
        errors.append("candidate counts differ")
    for index, source_field in enumerate(source_fields):
        if not isinstance(source_field, dict):
            continue
        if source_field.get("edit_allowed_in_android_general") is not False or source_field.get("editing_status") != "blocked":
            errors.append("source field " + str(index) + ": unsafe editability state")
    if source.get("general_android_write_allowlist") != []:
        errors.append("source allowlist must remain empty for this guard revision")
    if type(promotion.get("approved_for_general_edit")) is not int or promotion["approved_for_general_edit"] != 0:
        errors.append("promotion approval count must be zero for this guard revision")
    for field in fields:
        if not isinstance(field, dict):
            continue
        fid = str(field.get("id"))
        if field.get("current_state") != "candidate_read_only":
            errors.append(fid + ": unexpected access state")
        if field.get("android_edit_allowed") is not False or field.get("pc1x_write_allowed") is not False:
            errors.append(fid + ": unsafe permission")
        statuses = field.get("gates")
        if not isinstance(statuses, dict) or set(statuses) != gates:
            errors.append(fid + ": missing or extra gates")
            continue
        if any(value != "not_independently_proven" for value in statuses.values()):
            errors.append(fid + ": unexpected verified/unknown gate; manual review required")
    return errors

def main():
    promotion = json.loads(PROMOTION.read_text(encoding="utf-8"))
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    errors = check(promotion, source)
    if errors:
        for error in errors:
            print("FAIL:", error)
        raise SystemExit(1)
    print("PASS: 56 candidate IDs reconciled, 10 gates per field, zero edit/write permissions")

if __name__ == "__main__":
    main()
