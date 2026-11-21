#!/usr/bin/env python3
"""Validate PC1X coverage matrix without granting hardware capabilities."""
import json
import sys
from pathlib import Path

EXPECTED = {"program_common", "layer", "keymap", "algorithm_dsp", "filter", "envelope", "lfo", "modulation", "amp", "fx", "controller", "routing", "setup"}

def validate(data):
    assert data["schema_version"] == "pc1x-engine-coverage/1"
    assert data["candidate_total"] == 56 and data["write_verified_total"] == 0
    assert data["completeness_denominator"] is None
    groups = data["families"]
    assert {g["id"] for g in groups} == EXPECTED and len(groups) == len(EXPECTED)
    ids = []
    for g in groups:
        assert g["candidate_count"] == len(g["candidate_ids"])
        assert g["pc1x_os101_write_verified_count"] == 0
        assert g["access"] == "candidate_read_only_or_unknown"
        assert g["unknown_total"] is True and g["dependencies_verified"] is False
        assert g["source_refs"] and all(isinstance(x, str) and x for x in g["source_refs"])
        assert g["priority"] in ("P0", "P1", "P2")
        ids.extend(g["candidate_ids"])
    assert len(ids) == 56 and len(set(ids)) == 56
    return True

if __name__ == "__main__":
    validate(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    print("PASS: 56 unique candidates, 13 families, zero writable, unknown total")
