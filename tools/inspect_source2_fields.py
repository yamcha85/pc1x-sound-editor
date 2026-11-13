#!/usr/bin/env python3
"""Read-only inspection of PC2 editor Source2 quartets in PC1X decoded Program.

PC1X Next's PC2 Manager Solar Lead experiment isolated four consecutive bytes
per Pitch, Filter and Amp block: Depth SOURCE SELECTOR, numeric Min Depth,
numeric Max Depth, and Source 2 selector. Display labels are emitted ONLY
on exact PC2 editor sample-code matches, never extrapolated into a codec.
There is no MIDI/firmware write and no PC1X audio validation.
"""
from __future__ import annotations

from pathlib import Path
import json

REFERENCE = Path(__file__).resolve().parents[1]/"evidence"/"pc1x-next-source2-pitch-filter-amp-2026-11-13.json"
BODY_BASE=290
STRIDE=232
GROUPS={
 "Pitch":(174,175,176,177),
 "Filter DSP1":(190,191,192,193),
 "Final Amp":(222,223,224,225)
}
EXPECTED={offset for offsets in GROUPS.values() for offset in offsets}


def load_reference(path:Path=REFERENCE)->dict:
    ref=json.loads(path.read_text(encoding="utf-8"))
    controls=ref["controls"]
    if len(controls)!=12 or {x["relative_layer_offset"] for x in controls}!=EXPECTED:
        raise ValueError("Expected exactly 12 unique Source2 quartet offsets")
    return ref


def inspect_layer_source2(body:bytes,layer_index:int,reference:dict|None=None)->dict:
    if not 0<=layer_index<=3:
        raise ValueError("layer_index must be 0..3")
    start=BODY_BASE+STRIDE*layer_index
    if len(body)<start+STRIDE:
        raise ValueError("Body too short for selected decoded Program layer")
    ref=reference if reference is not None else load_reference()
    groups={"Pitch":[],"Filter DSP1":[],"Final Amp":[]}
    for ctrl in ref["controls"]:
        rel=ctrl["relative_layer_offset"]
        raw=body[start+rel]
        matched=next((v for v in [ctrl["baseline"],*ctrl["variants"]]
                      if v["raw"]==raw),None)
        key="Pitch" if ctrl["id"].startswith("pitch_") else (
            "Filter DSP1" if ctrl["id"].startswith("filter_") else "Final Amp")
        groups[key].append({
            "id":ctrl["id"],
            "control_label_pc2_manager":ctrl["editor_control"],
            "relative_layer_offset":rel,
            "absolute_decoded_offset":start+rel,
            "raw_hex":f"{raw:02X}",
            "raw_unsigned":raw,
            "editor_display_if_exact_sample":None if matched is None else matched["display"],
            "sample_matched":matched is not None,
            "depth_is_source_selector_not_numeric":ctrl["id"].endswith("depth_source_selector"),
            "unit_or_kind":ctrl["kind"],
        })
    for key,entries in groups.items():
        entries.sort(key=lambda x:x["relative_layer_offset"])
        if tuple(x["relative_layer_offset"] for x in entries)!=GROUPS[key]:
            raise ValueError(f"Unexpected {key} quartet order")
    return {
        "layer_number":layer_index+1,
        "source2_quartet_candidates":groups,
        "per_page_field_order":["Depth source selector","Min Depth","Max Depth","Source 2"],
        "source2_depth_is_source_selector":True,
        "separate_from_source1_numeric_depth":True,
        "source2_off_does_not_prove_modulation_audible":True,
        "no_intermediate_baseline_in_editor_source2_experiments":True,
        "complete_min_max_codec_known":False,
        "universal_source_ids_proven":False,
        "pc1x_hardware_write_echo_audio_verified":False,
        "pc1x_os202_compatibility_verified":False
    }


def verify_reference_metadata(path:Path=REFERENCE)->dict:
    ref=load_reference(path)
    count=0
    for item in ref["controls"]:
        samples=[item["baseline"],*item["variants"]]
        if len(samples)!=4 or len({v["raw"] for v in samples})!=4:
            raise ValueError("Each Source2 field needs baseline+3 distinct variants")
        for v in samples:
            if int(v["hex"],16)!=v["raw"]:
                raise ValueError(f"Invalid hex for {item['id']}")
        if item["pc2_extracted_offset"]-194 != item["relative_layer_offset"]:
            raise ValueError("PC2 extracted layer offset mismatch")
        if item["pc1x_os101_candidate_layer1_offset"] != 290+item["relative_layer_offset"]:
            raise ValueError("PC1X candidate layer offset mismatch")
        if item["isolated_full_body_diff_bytes"]!=1:
            raise ValueError("Variant did not change exactly one byte")
        count+=len(item["variants"])
    if count!=36 or ref["provenance"]["locally_validated_reference_resets"]!=12:
        raise ValueError("Unexpected variant or reset count")
    pitch=next(x for x in ref["controls"] if x["id"]=="pitch_max_depth")
    samples=[pitch["baseline"],*pitch["variants"]]
    if [x["raw"] for x in samples]!=[35,36,39,46] or [x["display"] for x in samples]!=[50,55,70,110]:
        raise ValueError("Pitch Max samples must preserve 2E -> 110ct observed outlier")
    if 50+5*(46-35)==samples[-1]["display"]:
        raise ValueError("Pitch Max sample cannot be treated as global linear scale")
    return {
        "controls":len(ref["controls"]),
        "isolated_variants":count,
        "exact_reference_resets_reported":12,
        "all_tests_from_original_without_intermediate":True,
        "pitch_max_global_five_cents_per_code_rejected":True,
        "metadata_consistent":True,
        "raw_pc2_files_and_manifest_independently_hash_verified":False
    }
