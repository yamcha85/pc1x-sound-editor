#!/usr/bin/env python3
"""Read-only DSP1 function candidate for PC1X-aligned Program bodies.

Based ONLY on PC2 Manager 1.1's normalized saved Solar Lead GUI experiment:
rel183 raw 02 -> 2POLE LOWPASS, 03 -> BANDPASS FILT; A1->B changed one
byte and B reopened with BANDPASS. GUI rollback C is NOT byte-identical:
unassigned relative byte227 changed 05 -> 01. Neither field was tested
on a PC1X; no MIDI/SysEx writes or DSP1 algorithm lookup extrapolation.
"""
from __future__ import annotations

import json
from pathlib import Path

REFERENCE=Path(__file__).resolve().parents[1]/"evidence"/"pc2-manager-dsp1-ab-c-2026-11-13.json"
LAYER_BASE=290
STRIDE=232
DSP1_REL=183
ROLLBACK_UNASSIGNED_REL=227


def load_reference(path:Path=REFERENCE)->dict:
    return json.loads(path.read_text(encoding="utf-8"))


def inspect_layer_dsp1(body:bytes,layer_index:int,reference:dict|None=None)->dict:
    if not 0<=layer_index<4:
        raise ValueError("layer_index must be 0..3")
    start=LAYER_BASE+layer_index*STRIDE
    if len(body)<start+STRIDE:
        raise ValueError("Body is too short for a complete layer")
    source=reference if reference is not None else load_reference()
    raw=body[start+DSP1_REL]
    sample=next((item for item in source["dsp1_selector"]["sample_labels"]
                 if int(item["hex"],16)==raw),None)
    residual=body[start+ROLLBACK_UNASSIGNED_REL]
    return {
        "layer_number":layer_index+1,
        "dsp1_function_candidate":{
            "relative_layer_offset":DSP1_REL,
            "absolute_decoded_body_offset":start+DSP1_REL,
            "raw_hex":f"{raw:02X}",
            "pc2_manager_display_if_exact_sample":None if sample is None else sample["pc2_manager_display"],
            "sample_matched":sample is not None,
            "meaning_context":"PC2 Manager Solar Lead normalized A/B, not measured PC1X audio",
            "general_function_id_table_known":False,
            "pc1x_hardware_tested":False
        },
        "unassigned_byte_227":{
            "relative_layer_offset":ROLLBACK_UNASSIGNED_REL,
            "absolute_decoded_body_offset":start+ROLLBACK_UNASSIGNED_REL,
            "raw_hex":f"{residual:02X}",
            "semantic":"UNKNOWN",
            "do_not_label_clipping":True,
            "observed_ab_c_residue":{"A1":"05","C":"01"}
        },
        "evidence":["EDITOR_PC2","PC1X_PROGRAM_ALIGNMENT_ONLY"],
        "pc1x_os202_compatibility_proven":False,
        "rollback_byte_identical":False,
        "no_device_write_echo_audio_test":True
    }


def verify_reference_metadata(path:Path=REFERENCE)->dict:
    r=load_reference(path)
    p=r["provenance"]
    if not p["binary_files_and_screenshots_available_in_this_repository"] is False:
        raise ValueError("Raw files unexpectedly assumed present")
    original=r["original_container"]
    if original["length_bytes"] != 160492:
        raise ValueError("Original container length changed")
    base=r["normalized"]
    if base["file_length_bytes"]!=82752 or base["solar_lead_extracted_body_length"]!=1096:
        raise ValueError("Normalized file/body size mismatch")
    if base["first_layer_start_in_file"]!=base["solar_lead_body_start_in_file"]+base["first_layer_start_in_body"]:
        raise ValueError("First layer start arithmetic mismatch")
    for item in base["files"]:
        if item["length_bytes"]!=82752 or len(item["sha256"])!=64 or any(c not in "0123456789abcdef" for c in item["sha256"]):
            raise ValueError("Invalid file metadata")
    files={x["id"]:x["sha256"] for x in base["files"]}
    if set(files)!={"A0","A1","B","C"}:
        raise ValueError("Not exactly A0,A1,B,C")
    if files["A0"]!=files["A1"] or files["A1"]==files["B"] or files["A1"]==files["C"]:
        raise ValueError("Incorrect reported A/B/C equality relationships")
    d={f"{x['from']}->{x['to']}":x["changed"] for x in r["differences"]}
    if set(d)!={"A0->A1","A1->B","B->C","A1->C"}:
        raise ValueError("Unexpected A/B/C comparison set")
    if d["A0->A1"]:
        raise ValueError("A0 and A1 must be identical")
    expectations={
        "A1->B":[(183,"02","03")],
        "B->C":[(183,"03","02"),(227,"05","01")],
        "A1->C":[(227,"05","01")],
    }
    for key,expected in expectations.items():
        got=d[key]
        if [(v["relative_layer_offset"],v["before_hex"],v["after_hex"]) for v in got]!=expected:
            raise ValueError(f"Unexpected {key} deltas")
        for item in got:
            if item["pc2_body_offset"]!=base["first_layer_start_in_body"]+item["relative_layer_offset"]:
                raise ValueError("Body offset inconsistency")
            if item["full_file_offset"]!=base["solar_lead_body_start_in_file"]+item["pc2_body_offset"]:
                raise ValueError("File offset inconsistency")
    sel=r["dsp1_selector"]
    if sel["relative_offset"]!=183 or [x["hex"] for x in sel["sample_labels"]] != ["02","03"]:
        raise ValueError("DSP1 sample identity incorrect")
    if sel["pc1x_os101_candidate_offsets_four_layers"]!=[473,705,937,1169]:
        raise ValueError("PC1X candidate offsets inconsistent with Solar Lead alignment")
    residue=r["unresolved_byte"]
    if residue["relative_offset"]!=227 or residue["a1_hex"]!="05" or residue["c_hex"]!="01" or not residue["no_proof_that_byte_is_clipping"]:
        raise ValueError("Unknown byte227 must remain unlabeled")
    return {
        "reported_files":4,"normalized_A0_A1_byte_equal":True,
        "dsp1_selector_relative":183,"dsp1_verified_pc2_samples":{"02":"2POLE LOWPASS","03":"BANDPASS FILT"},
        "A1_to_B_changed_bytes":1,"B_to_C_changed_bytes":2,"A1_to_C_changed_bytes":1,
        "residual_byte227_unassigned":True,"exact_binary_rollback_succeeded":False,
        "metadata_consistent":True,"source_bin_sha_or_diff_independently_recomputed":False
    }
