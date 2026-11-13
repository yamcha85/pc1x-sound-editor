#!/usr/bin/env python3
"""Read-only interpretation of a shared Ampenv Loop/Count candidate byte.

The PC1X Next editor experiments are PC2 Manager 1.1 observations only:
6 Loop changes, 3 Loop Count changes, one combined change, 3 rollbacks.
No hardware PC1X writes/echo or audio measurements of this field.

Do not attempt Program rewriting or extrapolate unknown Loop codes/counts.
"""
from __future__ import annotations

from pathlib import Path
import json

REFERENCE_PATH = Path(__file__).resolve().parents[1] / "evidence" / "pc1x-next-ampenv-loop-2026-11-13.json"
BODY_BASE = 290
LAYER_STRIDE = 232
LOOP_RELATIVE = 103
LOOP_SELECTOR_MASK = 0x07
COUNT_SHIFT = 3

PC2_LOOP_CODES = {0:"Off",1:"Seg1F",2:"Seg2F",3:"Seg3F",5:"Seg1B",6:"Seg2B",7:"Seg3B"}
PC2_COUNT_CODES = {0:"Inf",1:"1x",2:"2x",3:"3x"}
# Complete values observed in a single-control PC2 Manager experiment or one
# combined sample. Other mathematically separable values are still extrapolations.
OBSERVED_FULL_BYTES = {0x00,0x01,0x02,0x03,0x05,0x06,0x07,0x08,0x10,0x18,0x13}


def decode_ampenv_loop_byte(value: int) -> dict:
    if not 0 <= value <= 255:
        raise ValueError("Loop candidate must be one unsigned byte")
    selector = value & LOOP_SELECTOR_MASK
    count_code = value >> COUNT_SHIFT
    name = PC2_LOOP_CODES.get(selector)
    count_name = PC2_COUNT_CODES.get(count_code)
    return {
        "raw_hex":f"{value:02X}",
        "raw_unsigned":value,
        "loop_selector_bits":selector,
        "loop_label_if_sampled":name,
        "loop_code_04_unassigned":selector==4,
        "counter_code_from_upper_bits":count_code,
        "counter_label_if_sampled":count_name,
        "complete_byte_observed_in_pc2_editor":value in OBSERVED_FULL_BYTES,
        "labels_inferred_from_components_only":(
            value not in OBSERVED_FULL_BYTES and name is not None and count_name is not None
        ),
        "sampled_code_status": (
            "observed-full-byte" if value in OBSERVED_FULL_BYTES
            else "unknown-component" if name is None or count_name is None
            else "component-combination-unverified"
        ),
        "semantics_status":"PC2 Manager controlled edit correlation only; no PC1X device/OS2.02 validation",
    }


def inspect_layer_loop(data: bytes, layer_index: int) -> dict:
    if not 0 <= layer_index <= 3:
        raise ValueError("layer index must be in 0..3")
    at = BODY_BASE + layer_index * LAYER_STRIDE + LOOP_RELATIVE
    if len(data) <= at:
        raise ValueError("decoded Program body shorter than required byte")
    result=decode_ampenv_loop_byte(data[at])
    result.update({
        "layer_number":layer_index+1,
        "relative_layer_offset":LOOP_RELATIVE,
        "absolute_decoded_offset":at,
        "two_editor_controls_share_one_byte":True,
        "pc2_extracted_layer1_offset":297,
        "candidate_pc1x_hardware_echo_verified":False,
        "byte_406_separate_and_unassigned":True,
    })
    return result


def verify_reference_metadata(path: Path = REFERENCE_PATH) -> dict:
    """Validate only recorded facts, never claim to verify absent raw .body files."""
    reference=json.loads(path.read_text(encoding="utf-8"))
    for item in reference["loop_selector"]["editor_controls"]:
        val=int(item["raw_hex"],16)
        if val & LOOP_SELECTOR_MASK != val or val!=item["raw"]:
            raise ValueError(f"invalid selector evidence: {item}")
        if decode_ampenv_loop_byte(val)["loop_label_if_sampled"]!=item["label"]:
            raise ValueError(f"selector label mismatch: {item}")
    for item in reference["loop_counter"]["editor_controls"]:
        val=int(item["raw_hex"],16)
        if val & LOOP_SELECTOR_MASK or val != item["raw"]:
            raise ValueError(f"invalid count evidence: {item}")
        if decode_ampenv_loop_byte(val)["counter_label_if_sampled"]!=item["label"]:
            raise ValueError(f"count label mismatch: {item}")
    pair=reference["combination"]
    combined=int(pair["combined_raw_hex"],16)
    if (int(pair["component_selector_hex"],16)|int(pair["component_counter_hex"],16))!=combined:
        raise ValueError("combined selector/counter value does not match bitwise OR")
    n=reference["sample_inventory"]
    if n["selector_nonbaseline_variants"]+n["counter_nonbaseline_variants"]+n["combined_variants"]+n["exact_reference_resets"]!=n["total_locally_validated_samples"]:
        raise ValueError("inconsistent sample inventory")
    return {
        "local_samples_reported":n["total_locally_validated_samples"],
        "combined_hex":pair["combined_raw_hex"],
        "metadata_self_consistent":True,
        "raw_pc2_body_hashes_verified_here":False
    }
