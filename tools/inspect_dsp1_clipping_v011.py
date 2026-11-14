#!/usr/bin/env python3
"""Read-only DSP1 function + Clipping-related byte for decoded PC1X Programs.

PC2 Manager 1.1 Solar Lead, Natural ON, saved/reopened:
DSP1 at layer-rel183: raw 02=2POLE LOWPASS, 03=BANDPASS FILT, 04=NOTCH FILTER.
Clipping-related layer-rel227: ONLY under DSP1=02 with controlled edit
raw05=Medium, raw06=None. Prior DSP rollback showed raw01 with UI Medium,
so this byte is NOT a globally decoded clipping enum. The current user
uploaded only the README, not the binary PC2 files. No PC1X device test.
"""
from __future__ import annotations

import json
from pathlib import Path

EXPERIMENT=Path(__file__).resolve().parents[1]/"evidence"/"pc2-manager-dsp1-clipping-and-notch-2026-11-14.json"
BASE=290
STRIDE=232
DSP1_REL=183
CLIP_REL=227
DSP1_CODES={2:"2POLE LOWPASS",3:"BANDPASS FILT",4:"NOTCH FILTER"}
LOWPASS_CLIP_SAMPLES={5:"Medium",6:"None"}


def load_experiment(path:Path=EXPERIMENT)->dict:
    return json.loads(path.read_text(encoding="utf-8"))


def inspect_layer_dsp1_clipping(body:bytes,layer_index:int)->dict:
    if not 0<=layer_index<4:
        raise ValueError("layer_index must be 0..3")
    start=BASE+STRIDE*layer_index
    if len(body)<start+STRIDE:
        raise ValueError("Body too short for candidate layer")
    dsp_raw=body[start+DSP1_REL]
    clip_raw=body[start+CLIP_REL]
    # Important: raw 01 displayed Medium in previous rollback, and
    # raw 05/06 have only been isolated under the 02 DSP function.
    clip_display=LOWPASS_CLIP_SAMPLES.get(clip_raw) if dsp_raw==2 else None
    return {
        "layer_number":layer_index+1,
        "dsp1_function_candidate":{
            "relative_layer_offset":DSP1_REL,
            "absolute_decoded_offset":start+DSP1_REL,
            "raw_hex":f"{dsp_raw:02X}",
            "pc2_editor_display_if_exact_sample":DSP1_CODES.get(dsp_raw),
            "sample_matched":dsp_raw in DSP1_CODES,
            "full_algorithm_table_known":False,
            "no_pc1x_device_audio_test":True,
        },
        "clipping_related_candidate":{
            "relative_layer_offset":CLIP_REL,
            "absolute_decoded_offset":start+CLIP_REL,
            "raw_hex":f"{clip_raw:02X}",
            "pc2_editor_display_if_exact_lowpass_sample":clip_display,
            "conditional_on_dsp1_raw02":True,
            "sample_matched_with_correct_context":clip_display is not None,
            "raw_01_meaning_unresolved":True,
            "possible_shared_or_algorithm_dependent_storage":True,
            "full_clipping_codec_known":False,
            "no_pc1x_device_audio_test":True,
        },
        "evidence":["EDITOR_PC2","PC1X_BACKUP_ALIGNMENT_ONLY"],
        "baseline_editor_natural_on":True,
        "all_pc1x_offsets_structural_candidates":True,
        "pc1x_os202_compatibility_verified":False,
    }


def verify_experiment_metadata(path:Path=EXPERIMENT)->dict:
    x=load_experiment(path)
    assert x["provenance"]["natural"]=="ON"
    expected={"A1":"d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d",
              "D":"526300cb492b4f9801ac63500bae6ffe3e9b4973f43986bceb0aaf248ca40e5f",
              "E":"d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d",
              "F":"e8f6a5f82e1f0a9640da342c815ca3f48cf3c4af28bc88ed2fa75b5fee913148"}
    files=x["normalized"]["files"]
    reported={f["id"]:f["sha256"] for f in files}
    if reported!=expected or any(f["size_bytes"]!=82752 for f in files):
        raise ValueError("Unexpected normalized file inventory")
    if reported["A1"]!=reported["E"]:
        raise ValueError("Clipping restore should be byte-identical")
    if x["normalized"]["solar_lead_body_offset_in_container"]!=50374:
        raise ValueError("Body location mismatch")
    if x["normalized"]["solar_lead_layer1_offset"]!=194:
        raise ValueError("Layer location mismatch")
    expected_diffs={
        "A1->D":[(227,"05","06")],
        "D->E":[(227,"06","05")],
        "A1->E":[],
        "A1->F":[(183,"02","04"),(227,"05","01")],
    }
    diffs={f"{d['from']}->{d['to']}":d["changes"] for d in x["full_file_differences"]}
    if set(diffs)!=set(expected_diffs):
        raise ValueError("Unexpected diff keys")
    for pair,expect in expected_diffs.items():
        changes=diffs[pair]
        if [(y["relative"],y["before"],y["after"]) for y in changes]!=expect:
            raise ValueError(f"Unexpected {pair} differences")
        for c in changes:
            if c["pc2_body_offset"]!=194+c["relative"] or c["file_offset"]!=50374+c["pc2_body_offset"]:
                raise ValueError("Inconsistent offset arithmetic")
    dsp=x["observed"]["dsp1_function_selector"]
    clipping=x["observed"]["clipping_related_byte"]
    if [(p["raw_hex"],p["display"]) for p in dsp["sampled_names"]] != [
       ("02","2POLE LOWPASS"),("03","BANDPASS FILT"),("04","NOTCH FILTER")]:
        raise ValueError("DSP1 editor sampling mismatch")
    if [(p["raw_hex"],p["display"]) for p in clipping["isolated_controls_under_dsp1_02"]] != [
       ("05","Medium"),("06","None")]:
        raise ValueError("Clipping editor sampling mismatch")
    if clipping["second_state_from_previous_C"]!={"dsp1_hex":"02","raw_227_hex":"01","ui_clipping":"Medium"}:
        raise ValueError("Prior ambiguous C context was dropped")
    if clipping["raw_01_label_derived"] or not clipping["E_equals_A1_full_file"]:
        raise ValueError("Invalid extrapolation of unknown raw01 or clipping reset")
    return {
        "stable_normalized_baseline":"A1",
        "isolated_clipping_variants":1,
        "byte_identical_clipping_restore":True,
        "dsp1_sampled_gui_function_count":3,
        "third_function_notch_two_byte_diff":True,
        "raw01_semantics": "unknown",
        "pc1x_hardware_validation":False,
        "source_binary_hashes_or_diffs_independently_recomputed":False,
        "metadata_consistent":True,
    }
