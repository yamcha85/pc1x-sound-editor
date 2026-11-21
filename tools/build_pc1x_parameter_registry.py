#!/usr/bin/env python3
"""Create an evidence-preserving, FAIL-CLOSED PC1X editor parameter registry.

This is metadata only, not an editor, SysEx packer or MIDI writer. GUI may
display all 56 candidates; none is writable under current allowlist.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json"

def category_for(field_id):
    text = field_id.lower()
    for key, category in (
        ("keymap", "keymap"), ("dsp", "dsp"), ("filter", "filter"),
        ("amp", "amplifier"), ("env", "envelope"), ("lfo", "lfo"),
        ("fun", "modulation"), ("source", "modulation"),
        ("pitch", "pitch"), ("effect", "effects"), ("fx", "effects"),
        ("stereo", "stereo"), ("clip", "dsp"),
    ):
        if key in text:
            return category
    return "unclassified"

def create_registry(matrix):
    """Derive metadata exclusively from evidenced fields, without fabricated ranges."""
    fields = matrix["fields"]
    ids = [f["id"] for f in fields]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate field IDs in evidence matrix")
    allowlist = matrix["general_android_write_allowlist"]
    # Design gate: this revision has no reviewed, field-specific serializer. Do
    # not silently promote fields even if a future matrix is updated.
    if allowlist:
        raise ValueError("Nonempty write allowlist needs a new reviewed registry generator")
    result = []
    for f in fields:
        if f.get("edit_allowed_in_android_general") is not False:
            raise ValueError("Unexpected editable field; refuse automatic promotion: " + f["id"])
        candidate_offsets = [entry["decoded_body_bytes"] for entry in f["projected_offsets"]]
        result.append({
            "id": f["id"],
            "display_name": f.get("field_role") or f["id"],
            "category": category_for(f["id"]),
            "scope": "layer",
            "location": {
                "layer_relative_offset_candidate": f["layer_relative_offset"],
                "width_bytes_candidate": f["decoded_width_bytes"],
                "candidate_offsets_per_layer": candidate_offsets
            },
            "value_encoding": "candidate raw value; no general verified PC1X type/scale",
            "value_constraints": {
                "valid_write_range": None,
                "enum_verified_pc1x": None,
                "units_verified_pc1x": None
            },
            "access": {
                "mode": "candidate_read_only",
                "can_stage_edit": False,
                "can_export_installable": False,
                "can_transmit": False
            },
            "evidence": {
                "levels": [e["tier"] for e in f.get("evidence_declared_in_atlas", [])],
                    "device_readback_status": f.get("device_field_level_status") or "Not established",
                "ambiguity": f.get("ambiguity") or "unknown",
                "missing_proof": f.get("missing_proof") or "not established",
                "context": f.get("context") or {},
                "pc2_samples_only": f.get("observed_pc2_samples") or []
            }
        })
    return {
        "schema_version": "0.1",
        "instrument": "Kurzweil PC1X internal sound engine",
        "generated_from": "evidence/pc1x-edit-allowlist-matrix-v0.14.json",
        "supported_scope": "candidate layers 1..4 in observed Program frame; firmware/user Program semantics NOT established",
        "candidate_count": len(result),
        "writable_count": 0,
        "parameters": result
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write JSON to local file rather than stdout")
    args = parser.parse_args()
    matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
    registry = create_registry(matrix)
    result = json.dumps(registry, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")

if __name__ == "__main__":
    main()
