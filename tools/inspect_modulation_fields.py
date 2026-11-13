#!/usr/bin/env python3
"""Inspect nine candidate PC2 Manager Source1/Depth/FUN1 Program fields read-only.

Fields were isolated by PC1X Next in PC2 Manager Solar Lead Natural OFF.
The returned editor labels are restricted to exact PC2 sample byte codes.
Filter Source1 numeric Depth variants were observed only against a separate
LFO1-selected baseline. No MIDI, SysEx writes or general codec inference.
"""
from __future__ import annotations

import json
from pathlib import Path

REFERENCE=Path(__file__).resolve().parents[1]/"evidence"/"pc1x-next-modulation-routing-2026-11-13.json"
BODY_BASE=290
STRIDE=232
EXPECTED_REL={39,40,41,172,173,188,189,220,221}
SOURCE_FILTER_REL=188
DEPTH_FILTER_REL=189
LFO1_ID=114


def load_reference(path:Path=REFERENCE)->dict:
    ref=json.loads(path.read_text(encoding="utf-8"))
    fields=ref["controls"]
    if len(fields)!=9 or len({x["relative_layer_offset"] for x in fields})!=9:
        raise ValueError("Expected nine unique isolated modulation controls")
    if {x["relative_layer_offset"] for x in fields}!=EXPECTED_REL:
        raise ValueError("Unexpected modulation relative layer offsets")
    return ref


def inspect_layer_modulation(body:bytes,layer_index:int,reference:dict|None=None)->dict:
    if not 0<=layer_index<4:
        raise ValueError("Layer index must be in 0..3")
    start=BODY_BASE+layer_index*STRIDE
    if len(body)<start+STRIDE:
        raise ValueError("Decoded Program body too short")
    ref=reference if reference is not None else load_reference()
    groups={"FUN 1":[],"Pitch":[],"Filter DSP1":[],"Final Amp":[]}
    for item in ref["controls"]:
        raw=body[start+item["relative_layer_offset"]]
        sample=next((x for x in [item["original_value"],*item["isolated_variants"]]
                     if x["raw"]==raw),None)
        # Filter Depth variants were isolated with the LFO1-selected baseline.
        # Its -1700ct reference was observed in both original and intermediate.
        if item["id"]=="filter_source1_depth":
            source=body[start+SOURCE_FILTER_REL]
            if source not in (114,121):
                sample=None
            elif source!=114 and raw!=item["original_value"]["raw"]:
                sample=None
        row={
            "id":item["id"],
            "pc2_manager_page":item["editor_page"],
            "pc2_manager_control":item["editor_control"],
            "relative_layer_offset":item["relative_layer_offset"],
            "absolute_offset":start+item["relative_layer_offset"],
            "raw_unsigned":raw,"raw_hex":f"{raw:02X}",
            "editor_label_if_exact_sample":None if sample is None else sample["label"],
            "sample_matched_with_required_baseline":sample is not None,
            "kind":item["kind"],
            "reference_for_editor_tests":item["baseline_key"],
            "pc1x_hardware_tested":False
        }
        if item["id"].startswith("fun1_"):
            group="FUN 1"
        elif item["id"].startswith("pitch_"):
            group="Pitch"
        elif item["id"].startswith("filter_"):
            group="Filter DSP1"
        else:
            group="Final Amp"
        groups[group].append(row)
    src=body[start+SOURCE_FILTER_REL]
    amount=body[start+DEPTH_FILTER_REL]
    filter_depth_sample=next(x for x in groups["Filter DSP1"] if x["id"]=="filter_source1_depth")
    return {
        "layer_number":layer_index+1,
        "modulation_candidates":groups,
        "filter_lfo1_to_frequency_route_observed_in_pc2_editor":{
            "source1_byte_offset":start+SOURCE_FILTER_REL,
            "source1_raw_hex":f"{src:02X}",
            "source1_is_lfo1_on_this_body":src==LFO1_ID,
            "depth_byte_offset":start+DEPTH_FILTER_REL,
            "depth_raw_hex":f"{amount:02X}",
            "pc2_editor_depth_sample_when_lfo1_selected":(
                filter_depth_sample["editor_label_if_exact_sample"] if src==LFO1_ID else None
            ),
            "destination_inferred_from_pc2_editor_page":"Frequency (2POLE LOWPASS), DSP1",
            "standalone_destination_id_found":False,
            "pc1x_audio_modulation_verified":False,
        },
        "baseline_solar_lead_natural_off_only":True,
        "pc1x_os101_program_alignment_only":True,
        "pc1x_os202_compatibility_unknown":True,
        "general_controller_or_depth_codec_verified":False,
        "source2_depth_selector_is_not_source1_numeric_depth":True,
    }


def verify_reference_metadata(path:Path=REFERENCE)->dict:
    ref=load_reference(path)
    count=0
    for item in ref["controls"]:
        samples=[item["original_value"],*item["isolated_variants"]]
        if len(samples)!=4 or len({v["raw"] for v in samples})!=4:
            raise ValueError("Each field must have baseline and 3 distinct variants")
        if any(int(v["hex"],16)!=v["raw"] for v in samples):
            raise ValueError("Hex/raw mismatch in samples")
        if item["pc2_manager_extracted_offset"]-194!=item["relative_layer_offset"]:
            raise ValueError("Incorrect PC2 Manager first layer offset")
        if item["pc1x_os101_candidate_first_layer_offset"]!=290+item["relative_layer_offset"]:
            raise ValueError("Incorrect PC1X candidate offset")
        if item["isolated_diff_from_selected_baseline"]!=1:
            raise ValueError("Not an isolated one-byte edit")
        if item["id"]=="filter_source1_depth":
            if item["baseline_key"]!="lfo1_selected" or item["isolated_diff_from_original"]!=2:
                raise ValueError("Filter depth must use intermediate LFO1 reference")
        else:
            if item["baseline_key"]!="original" or item["isolated_diff_from_original"]!=1:
                raise ValueError("Unexpected comparison baseline")
        count+=len(item["isolated_variants"])
    v=ref["verification"]
    if count!=27 or v["accepted_isolated_variants"]!=27 or v["accepted_exact_baseline_resets"]!=9:
        raise ValueError("Invalid experiment inventory")
    original=ref["reference_bodies"]["original"]
    middle=ref["reference_bodies"]["lfo1_selected"]
    d=middle["diff_to_original"]
    if d["pc2_extracted_offset"]!=382 or d["hex_before"]!="79" or d["hex_after"]!="72":
        raise ValueError("Invalid LFO1 selected intermediate")
    for item in ref["controls"]:
        if item["id"]=="amp_source1_depth":
            for x in [item["original_value"],*item["isolated_variants"]]:
                signed=x["raw"] if x["raw"]<128 else x["raw"]-256
                if signed!=x["label"]:
                    raise ValueError("Amp depth signed8 samples inconsistent")
        if item["id"]=="pitch_source1_depth":
            if any(x["raw"]!=x["label"] for x in [item["original_value"],*item["isolated_variants"]]):
                raise ValueError("Pitch depth positive samples inconsistent")
    return {
        "controls":len(ref["controls"]),
        "variants":count,
        "exact_reference_resets_reported":v["accepted_exact_baseline_resets"],
        "intermediate_baseline_verified_metadata_only":True,
        "metadata_consistent":True,
        "source_body_and_manifest_hashes_independently_verified_here":False,
    }
