#!/usr/bin/env python3
"""Read-only candidate LFO1/LFO2 inspection from a decoded PC1X Program body.

PC1X Next isolated ten fields in PC2 Manager 1.1 (Solar Lead, Natural OFF).
Displayed values are looked up ONLY for exact recorded PC2 samples; the rate
codec's breakpoints and the PC1X sound-engine behavior are not established.
This tool sends no MIDI and does not mutate any Program.
"""
from __future__ import annotations

import json
from pathlib import Path

REFERENCE = Path(__file__).resolve().parents[1] / "evidence" / "pc1x-next-lfo1-lfo2-2026-11-13.json"
BODY_BASE=290
STRIDE=232
LFO_RELATIVE_RANGES={1:range(48,53), 2:range(56,61)}


def load_reference(path:Path=REFERENCE)->dict:
    ref=json.loads(path.read_text(encoding="utf-8"))
    fields=ref["controls"]
    if len(fields)!=10 or len({f["relative_layer_offset"] for f in fields})!=10:
        raise ValueError("Expected ten unique LFO fields")
    expected=set(LFO_RELATIVE_RANGES[1])|set(LFO_RELATIVE_RANGES[2])
    if {f["relative_layer_offset"] for f in fields}!=expected:
        raise ValueError("Unexpected LFO layer field offsets")
    return ref


def inspect_layer_lfos(body:bytes, layer_index:int, reference:dict|None=None)->dict:
    if not 0<=layer_index<4:
        raise ValueError("layer_index must be 0..3")
    start=BODY_BASE+layer_index*STRIDE
    if len(body)<start+STRIDE:
        raise ValueError("Decoded Program body too short")
    ref=reference if reference is not None else load_reference()
    groups={"LFO1":[],"LFO2":[]}
    for ctrl in ref["controls"]:
        raw=body[start+ctrl["relative_layer_offset"]]
        exact=next((x for x in [ctrl["reference"],*ctrl["variants"]] if x["raw"]==raw),None)
        row={
            "control_id":ctrl["id"],
            "editor_label":ctrl["label"],
            "relative_layer_offset":ctrl["relative_layer_offset"],
            "absolute_decoded_offset":start+ctrl["relative_layer_offset"],
            "raw_unsigned":raw,"raw_hex":f"{raw:02X}",
            "pc2_editor_display_if_exact_sample":None if exact is None else exact["display"],
            "sample_matched":exact is not None,
            "display_unit":ctrl["kind"],
            "no_general_rate_or_enum_decoder":True,
        }
        groups["LFO1" if ctrl["id"].startswith("lfo1_") else "LFO2"].append(row)
    return {
        "layer_number":layer_index+1,
        "candidate_lfo_blocks":groups,
        "pc2_editor_reference_state":"Solar Lead Natural OFF",
        "evidence_tiers":["EDITOR_PC2","PC1X_BACKUP_ALIGNMENT_ONLY"],
        "pc1x_hardware_write_echo_verified":False,
        "frequency_codec_fully_known":False,
        "important_notes":[
            "Values displayed only when matching an exact controlled PC2 Manager sample",
            "Two sampled Hz formulas have unknown transition and cannot be applied to other byte values",
            "Rate Control names are modulator-source labels, not proof of synchronization",
            "No dedicated Depth or Sync control observed in the LFO editor pane; may exist elsewhere",
            "No proof of PC1X OS 2.02 Program compatibility",
        ]
    }


def verify_reference_metadata(path:Path=REFERENCE)->dict:
    ref=load_reference(path)
    fields=ref["controls"]
    for field in fields:
        vals=[field["reference"],*field["variants"]]
        if len(vals)!=4 or len({x["raw"] for x in vals})!=4:
            raise ValueError(f"Control {field['id']} lacks distinct baseline plus 3 variants")
        if any(int(x["hex"],16)!=x["raw"] for x in vals):
            raise ValueError("hex/unsigned value mismatch")
        if field["pc1x_os101_candidate_first_layer_offset"] != field["pc2_manager_body_offset"] + 96:
            raise ValueError("Solar Lead PC2-PC1X alignment mismatch")
        if field["relative_layer_offset"] != field["pc2_manager_body_offset"] - 194:
            raise ValueError("Layer offset mismatch")
    for field in fields:
        if field["kind"]=="degrees":
            for point in [field["reference"],*field["variants"]]:
                if point["display"]!=point["raw"]*90:
                    raise ValueError("PC2 Phase sample rule not satisfied")
        if field["kind"]=="hz":
            for point in [field["reference"],*field["variants"]]:
                raw,hz=point["raw"],point["display"]
                expected=(raw/100) if raw in (0,1,4,11) else ((raw-26)/10)
                if abs(hz-expected)>1e-9:
                    raise ValueError("PC2 rate sample mismatch")
    if ref["validation"]["accepted_isolated_variants"]!=30 or ref["validation"]["accepted_exact_reference_resets"]!=10:
        raise ValueError("Variant/reset counts mismatch")
    anomaly=ref["validation"]["excluded_ambiguous_reset"]
    if anomaly["included_in_accepted_files"] or anomaly["observed_hex"]==anomaly["expected_reference_hex"]:
        raise ValueError("Excluded reset anomaly inconsistent")
    return {
        "controls":len(fields),
        "accepted_variants":30,
        "accepted_resets":10,
        "editor_sample_arithmetic_consistent":True,
        "excluded_anomalous_lfo2_phase_reset":True,
        "independent_raw_file_hash_verification":False
    }
