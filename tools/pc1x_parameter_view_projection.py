#!/usr/bin/env python3
"""Fail-closed read-only projection of the candidate PC1X atlas; no MIDI or serialization."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json"
MATRIX = ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json"

def build_views(atlas, matrix):
    source = atlas["fields"]
    evidence = matrix["fields"]
    if matrix["general_android_write_allowlist"]:
        raise ValueError("Baseline is no longer read-only; review a new schema/version")
    if len(source) != 56 or len(evidence) != 56 or matrix["candidate_count"] != 56:
        raise ValueError("Unexpected catalog cardinality; review baseline")
    ids = [f["id"] for f in source]
    mids = [f["id"] for f in evidence]
    if len(set(ids)) != 56 or ids != mids:
        raise ValueError("Atlas/evidence IDs are missing, duplicated or misaligned")
    result = []
    for a, m in zip(source, evidence):
        if not isinstance(a["id"], str) or not a["id"].strip() or m.get("ordinal") != len(result) + 1:
            raise ValueError("Invalid candidate ID or ordinal")
        if m.get("edit_allowed_in_android_general") is not False:
            raise ValueError("Candidate write flag is absent or not explicitly false")
        proof = m.get("missing_proof")
        status = m.get("device_field_level_status")
        if not all(isinstance(v, str) and v.strip() for v in (proof, status)):
            raise ValueError("Candidate evidence is incomplete")
        result.append({
            "schema_version": "pc1x-parameter-view/0.1",
            "parameter_id": a["id"],
            "scope": {"program": None, "layer": None, "algorithm": None, "os": "unknown"},
            "taxonomy": {"family": "unknown", "catalog_status": "candidate"},
            "display": {"label": a["id"].replace("_", " "), "value": None, "unit": None, "domain": None},
            "evidence": {"source_kind": "PC2_OBSERVATION", "pc1x_verified": False,
                         "missing_proof": [proof]},
            "capability": {"readable": "unknown", "offline_editable": False, "device_writable": False,
                           "block_reason": "PC1X contextual editing not verified; general allowlist empty. " + status},
            "dependencies": {"known": [], "completeness": "unknown"}
        })
    return result

def main():
    atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
    matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
    print(json.dumps(build_views(atlas, matrix), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
