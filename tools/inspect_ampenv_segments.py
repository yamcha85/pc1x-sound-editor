#!/usr/bin/env python3
"""Inspect Ampenv segment bytes in a decoded PC1X Program (read only).

The field offsets and *sampled* display codes are sourced from an external
PC1X Next handoff based on PC2 Manager 1.1 Solar Lead isolated experiments
with Natural OFF. This is a research atlas, NOT a PC1X write specification.
It does not transmit MIDI, alter input files, or extrapolate unknown codes.
"""
from __future__ import annotations

import json
from pathlib import Path
from inspect_ampenv_loop import inspect_layer_loop

REFERENCE = Path(__file__).resolve().parents[1] / "evidence" / "pc1x-next-ampenv-full-segments-2026-11-13.json"
STRIDE = 232
BODY_PREFIX = 290
UNASSIGNED_RELATIVE = 116


def load_reference(path: Path = REFERENCE) -> dict:
    evidence = json.loads(path.read_text(encoding="utf-8"))
    fields = evidence["field_entries"]
    if len(fields) != 13:
        raise ValueError("Expected 13 Ampenv fields in experimental reference")
    if len({f["relative_layer_offset"] for f in fields}) != len(fields):
        raise ValueError("Duplicate relative offsets")
    return evidence


def inspect_layer_segments(body: bytes, layer_index: int, reference: dict | None = None) -> dict:
    if not (0 <= layer_index <= 3):
        raise ValueError("layer_index must be in 0..3")
    start = BODY_PREFIX + layer_index * STRIDE
    if len(body) < start+STRIDE:
        raise ValueError("Decoded body is too short for selected layer")
    ref = reference if reference is not None else load_reference()
    fields = []
    for entry in ref["field_entries"]:
        relative = entry["relative_layer_offset"]
        byte = body[start+relative]
        lookup = [entry["reference"], *entry["isolated_variants"]]
        exact = next((x for x in lookup if x["byte"] == byte), None)
        fields.append({
            "id":entry["id"],
            "display_name_pc2":entry["label"],
            "kind":"level" if entry["kind"] == "level_pct" else "duration",
            "relative_offset":relative,
            "absolute_offset":start+relative,
            "raw_hex":f"{byte:02X}",
            "raw_decimal":byte,
            "pc2_editor_display_if_exact_sample":(
                f"{exact['display']}%" if entry["kind"]=="level_pct" else
                f"{exact['display']:.3f} s" if exact is not None else None
            ) if exact is not None else None,
            "sample_matched":exact is not None,
            "evidence":"EDITOR_PC2 + read-only PC1X baseline alignment; not a PC1X hardware field test",
        })
    unknown = body[start+UNASSIGNED_RELATIVE]
    return {
        "layer_number":layer_index+1,
        "amplitude_envelope_13_field_candidates":fields,
        "unassigned_byte_after_release2_time":{
            "relative_offset":UNASSIGNED_RELATIVE,
            "absolute_offset":start+UNASSIGNED_RELATIVE,
            "raw_hex":f"{unknown:02X}",
            "raw_decimal":unknown,
            "not_labeled_as_release3_level":True
        },
        "natural_expected_for_pc2_editor_baseline":"OFF",
        "sustain_separately_identified":False,
        "loop_control_offset_known":True,
        "ampenv_loop_counter_shared_byte_v06":inspect_layer_loop(body,layer_index),
        "pc1x_hardware_writes_verified":False,
        "no_auto_interpolation":True,
        "notes":[
            "Displayed values come only from EXACT isolated PC2 Manager samples",
            "Unknown codes, including 01-03 duration bytes, are not converted to seconds",
            "Byte 00 was explicitly shown as 0.000 s in sampled zero-duration segments",
            "Loop selector and Loop Count share one byte at relative 103 in PC2 Manager; candidate PC1X 393, not device tested",
            "The observed 194->290 offset translation is specific to Solar Lead datasets",
            "OS 1.01 was compared by collaborator; no OS 2.02 Program compatibility confirmed"
        ],
    }
