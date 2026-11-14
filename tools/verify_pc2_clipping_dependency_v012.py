#!/usr/bin/env python3
"""Verify PC2 Manager README (10) handoff metadata; NEVER validates absent raw .pc2 files.

The manifest only attests hashes/diffs from PC1X Next and is not proof of
physical PC1X compatibility or an algorithm-independent Clipping codec.
"""
from __future__ import annotations
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "evidence" / "pc2-manager-dsp1-clipping-dependency-2026-11-14.json"
EXPECTED = {
    "F->F0": [], "B->B0": [], "C->C0": [],
    "C0->C1": [("01", "02")], "C1->C2": [("02", "01")],
    "C0->C2": [], "A1->C0": [("05", "01")], "D->C1": [("06", "02")],
}
STATES = {
    "A1": ("02", "05"), "D": ("02", "06"),
    "C": ("02", "01"), "C0": ("02", "01"),
    "C1": ("02", "02"), "C2": ("02", "01"),
    "B": ("03", "05"), "B0": ("03", "05"),
    "F": ("04", "01"), "F0": ("04", "01"),
}

def check_manifest(path: Path = DEFAULT) -> dict:
    m = json.loads(Path(path).read_text(encoding="utf-8"))
    if m.get("scope") != "PC2 Manager only, no hardware":
        raise ValueError("Scope must explicitly exclude PC1X hardware")
    samples = m["samples"]
    if set(samples) != set(STATES) or set(m["diffs"]) != set(EXPECTED):
        raise ValueError("Unexpected sample inventory or diff inventory")
    for name, (dsp, clip) in STATES.items():
        s = samples[name]
        if s["bytes"] != 82752 or not re.fullmatch(r"[0-9a-f]{64}", s["sha256"]):
            raise ValueError(f"Bad length/hash metadata for {name}")
        if (s["body_offset_377"], s["body_offset_421"]) != (dsp, clip):
            raise ValueError(f"Changed referenced PC2 bytes for {name}")
    for pair, expected in EXPECTED.items():
        a,b = pair.split("->")
        changes = m["diffs"][pair]
        if [(c["before"], c["after"]) for c in changes] != expected:
            raise ValueError(f"Unexpected changes for {pair}")
        if not changes and samples[a]["sha256"] != samples[b]["sha256"]:
            raise ValueError(f"Reported equal files have different hashes for {pair}")
        if changes and samples[a]["sha256"] == samples[b]["sha256"]:
            raise ValueError(f"Reported different files have equal hashes for {pair}")
        for c in changes:
            if (c["layer_relative"], c["body_offset"], c["file_offset"]) != (227,421,50795):
                raise ValueError(f"Wrong byte coordinate in {pair}")
            if (c["before"], c["after"]) != (samples[a]["body_offset_421"], samples[b]["body_offset_421"]):
                raise ValueError(f"Diff inconsistent with sample state for {pair}")
    if (int(samples["A1"]["body_offset_421"],16) ^
        int(samples["C0"]["body_offset_421"],16)) != 0x04:
        raise ValueError("Observed separation bit mismatch")
    if (int(samples["D"]["body_offset_421"],16) ^
        int(samples["C1"]["body_offset_421"],16)) != 0x04:
        raise ValueError("Observed separation bit mismatch")
    return {
        "reported_samples": len(samples),
        "reported_comparisons": len(m["diffs"]),
        "reversible_lowpass_pairs": [("01","02"),("05","06")],
        "candidate_shared_bit": "0x04",
        "candidate_shared_bit_semantics_known": False,
        "pc1x_hardware_verified": False,
        "source_pc2_files_available": False,
        "hashes_independently_recomputed": False,
        "manifest_metadata_consistent": True,
    }

if __name__ == "__main__":
    print(json.dumps(check_manifest(), indent=2))
