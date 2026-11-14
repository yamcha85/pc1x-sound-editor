#!/usr/bin/env python3
"""Inspect PC1X OS 1.01 reported Program layer layout (read-only).

Designed for PC1X Next dumps of OS 1.01. This tool does NOT send or
modify SysEx, and does NOT prove keymap lookup or DSP behaviour.
Treat the PC2 keymap names as documented *reference names*, not as a
guarantee that every ID has the same meaning on all PC1X firmware.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from validate_pc1x_next_os101 import (
    read_single_sysex, decode_reported_form1_frame
)
from profile_pc2_keymap_field import DOCUMENTED_KEYMAPS
from inspect_lfo_fields import inspect_layer_lfos
from inspect_modulation_fields import inspect_layer_modulation
from inspect_source2_fields import inspect_layer_source2
from inspect_dsp1_function import inspect_layer_dsp1
from inspect_dsp1_clipping_v011 import inspect_layer_dsp1_clipping
from inspect_ampenv_segments import inspect_layer_segments

COMMON = 290
STRIDE = 232
FIELD_STEREO_KEYMAP_B_HIGH = 158
FIELD_STEREO_KEYMAP_B_LOW = 159
FIELD_KEYMAP_HIGH = 162
FIELD_KEYMAP_LOW = 163
FIELD_FILTER_CANDIDATE = 184
FIELD_STEREO_MODE_CANDIDATE = 7
STEREO_MASK_CANDIDATE = 0x20

# PC1X Next: isolated edits in PC2 Manager 1.1; offsets relative to one 232-byte layer.
# These positions were aligned against a PC1X OS 1.01 backup but NOT edited on PC1X.
AMPENV_RELATIVE_OFFSETS = {
    "natural": 72, "attack_adjust": 73, "release_adjust": 82,
    "attack1_time": 105, "release1_time": 113
}
PC2_ATTACK1_SAMPLED_SECONDS = {25: 0.44, 26: 0.46, 30: 0.54, 42: 0.78}
PC2_RELEASE1_SAMPLED_SECONDS = {32: 0.58, 33: 0.60, 37: 0.68, 49: 0.92}
PC2_ATTACK_ADJUST_SAMPLED = {230: "0.090x", 231: "0.100x", 241: "0.250x", 253: "0.730x"}
PC2_RELEASE_ADJUST_SAMPLED = {14: "3.600x", 13: "3.300x", 8: "2.000x", 1: "1.100x"}


def inspect_amp_envelope_candidate(data: bytes, layer_start: int) -> dict:
    """Read-only field labeling using only exactly sampled PC2 display values.

    Do not interpolate unknown codes; a PC2 editor display match is not a
    PC1X sound-engine measurement or a device-validation of the field.
    """
    raw = {key: data[layer_start + rel] for key, rel in AMPENV_RELATIVE_OFFSETS.items()}
    samples = {
        "attack_adjust": PC2_ATTACK_ADJUST_SAMPLED,
        "release_adjust": PC2_RELEASE_ADJUST_SAMPLED,
        "attack1_time": PC2_ATTACK1_SAMPLED_SECONDS,
        "release1_time": PC2_RELEASE1_SAMPLED_SECONDS,
    }
    result = {
        key: {
            "absolute_decoded_offset": layer_start + AMPENV_RELATIVE_OFFSETS[key],
            "raw_u8": value,
            "raw_hex": f"{value:02x}",
            "pc2_editor_display_if_sampled": (
                ("ON" if value == 1 else "OFF" if value == 0 else None)
                if key == "natural"
                else samples[key].get(value)
            ),
            "editor_context": (
                "Ampenv Natural flag" if key == "natural"
                else "Env Control speed multiplier, not duration" if key.endswith("_adjust")
                else "Ampenv segment duration; PC2 samples required Natural OFF"
            )
        } for key, value in raw.items()
    }
    return {
        "fields": result,
        "evidence_tiers": ["EDITOR_PC2", "PC1X_BACKUP_ALIGNMENT_ONLY"],
        "pc1x_hardware_write_echo_verified": False,
        "pc2_manager_sampled_seconds_formula": "seconds=0.02*(byte-3), only 8 tested samples",
        "warning": "Labels apply only to sampled PC2 editor values, not measured PC1X time/rate"
    }



def inspect_decoded_body(data: bytes) -> dict:
    if len(data) < COMMON + STRIDE:
        raise ValueError("Body too short for candidate layer structure")
    layers, remainder = divmod(len(data)-COMMON, STRIDE)
    if remainder != 0 or not (1 <= layers <= 4):
        raise ValueError("Decoded body is not one of the PC2-compatible 1..4 layer sizes")
    fields = []
    for i in range(layers):
        start = COMMON + i*STRIDE
        other_high, other_low = data[start+FIELD_STEREO_KEYMAP_B_HIGH:start+FIELD_STEREO_KEYMAP_B_LOW+1]
        high, low = data[start+FIELD_KEYMAP_HIGH:start+FIELD_KEYMAP_LOW+1]
        keymap_id = (high<<8) | low
        other_keymap_id = (other_high<<8) | other_low
        candidate = data[start+FIELD_FILTER_CANDIDATE]
        stereo_header_byte = data[start+FIELD_STEREO_MODE_CANDIDATE]
        fields.append({
            "layer":i+1, "relative_layer_base":start,
            "lfo1_lfo2_candidates_v07": inspect_layer_lfos(data, i),
            "modulation_source1_depth_fun1_candidates_v08": inspect_layer_modulation(data, i),
            "source2_quartet_candidates_v09": inspect_layer_source2(data, i),
            "dsp1_function_candidate_v010": inspect_layer_dsp1(data, i),
            "dsp1_function_clipping_candidates_v011": inspect_layer_dsp1_clipping(data, i),
            "amplitude_envelope_candidates": inspect_amp_envelope_candidate(data, start),
            "ampenv_segment_candidates_v05": inspect_layer_segments(data, i),
            "stereo_bit_0x20_candidate":{
                "offset":start+FIELD_STEREO_MODE_CANDIDATE,
                "raw_u8":stereo_header_byte,
                "raw_hex":f"{stereo_header_byte:02x}",
                "bit_0x20_set":bool(stereo_header_byte & STEREO_MASK_CANDIDATE),
                "other_bits_hex":f"{stereo_header_byte & ~STEREO_MASK_CANDIDATE:02x}",
                "evidence_tiers":["EDITOR_PC2"],
                "status":"candidate inferred from isolated PC2 editor Stereo OFF/ON (02->22, 06->26); NOT device-validated on PC1X",
                "left_right_assignment":"not established"
            },
            "stereo_keymap_selector_b_candidate":{
                "high_offset":start+FIELD_STEREO_KEYMAP_B_HIGH,
                "low_offset":start+FIELD_STEREO_KEYMAP_B_LOW,
                "high":other_high,
                "low":other_low,
                "value_unsigned16_be_candidate":other_keymap_id,
                "name_in_official_pc2_manual_subset_if_keymap":DOCUMENTED_KEYMAPS.get(other_keymap_id),
                "evidence_tiers":["STAT_PC2","EDITOR_PC2"],
                "device_echo_on_PC1X":"not yet observed for this field",
                "stereo_activation":"not established",
                "stereo_channel_orientation":"not established"
            },
            "keymap_id_candidate":{
                "high_offset":start+FIELD_KEYMAP_HIGH,
                "low_offset":start+FIELD_KEYMAP_LOW,
                "high":high, "low":low,
                "value_unsigned16_be":keymap_id,
                "name_in_official_pc2_manual_subset":DOCUMENTED_KEYMAPS.get(keymap_id),
                "evidence_status":"PC2 keymap reference, controlled PC2 editor, and PC1X Next OS 1.01 low-byte roundtrip",
                "evidence_tiers":["STAT_PC2","EDITOR_PC2","DEVICE_PC1X"]
            },
            "filter_coarse_candidate":{
                "offset":start+FIELD_FILTER_CANDIDATE,
                "raw_u8":candidate,
                "if_signed_twos_complement":candidate if candidate<128 else candidate-256,
                "evidence_status":"PC2 editor C2/C3/C4/C5 maps to signed values -24/-12/0/12; byte retained by PC1X OS 1.01, device scale not measured",
                "pc2_controlled_editor_note_code_if_same_codec":candidate if candidate<128 else candidate-256,
                "pc2_code_reference":"C4=0, C3=-12, C2=-24, C5=+12; unverified on PC1X",
                "editor_pc2_display_change":"C3 -> C4",
                "descriptor_16_bytes_matches_pc1x_original":"reported by PC1X Next, raw descriptor not supplied",
                "evidence_tiers":["STAT_PC2","EDITOR_PC2","DEVICE_PC1X"]
            }
        })
    return {
        "body_bytes":len(data), "candidate_common_prefix_bytes":COMMON,
        "candidate_record_stride_bytes":STRIDE,
        "candidate_layer_count":layers,
        "layers":fields,
        "important_limitations":[
            "No independent proof that PC1X OS 2.02 uses this layout",
            "The candidate keymap field uses an independently observed PC2 16-bit big-endian model",
            "An accepted Program dump may retain fields that are not used by the DSP",
            "For tested PC2 editor notes C2-C5, signed-byte reading matches 12 semitones per octave relative C4; PC1X mapping and Hertz unknown",
            "The PC2 editor has a candidate Stereo ON bit 0x20 at relative offset 7, but it has not been tested on PC1X",
            "A/B correspond to left-/right-named samples in one PC2 Stereo Grand example, not proven physical audio outputs",
            "PC1X Next confirmed original backup keymap B first-layer bytes 448-449 are 00 00, not a hardware write test",
            "Amplitude envelope values are PC2 Manager observations aligned to OS 1.01 backup, not tested via PC1X device roundtrip",
            "The 13 Ampenv segment fields in v0.5 are observed with Natural OFF only; unobserved codes have no display conversion",
            "No independent Sustain/Release 3 level mapping; relative byte 116 is unassigned",
            "LFO1/LFO2 relative bytes 48-52 and 56-60 use exact observed PC2 editor sample labels; general Rate Hz codec and modulation destinations unknown",
            "No PC1X device readback or audio test for LFO fields; OS 2.02 compatibility unknown",
            "Modulation Source1 numeric Depth is distinct from Source2 Depth selector; destination is PC2 editor page context, no universal destination ID identified",
            "Filter Depth tests used LFO1-selected intermediate body and show two differences versus original but one versus that intermediate",
            "Source2 Depth-source selector, Min/Max and Source2 are four adjacent fields for Pitch/Filter/Amp; numeric encodings are only sampled PC2 editor values",
            "Pitch Max Depth raw 2E displays 110ct, inconsistent with global 5ct/raw extrapolation",
            "PC2 Manager normalized Solar Lead A/B: DSP1 function rel183 raw02=2POLE LOWPASS and raw03=BANDPASS FILT; no PC1X device test or universal algorithm table",
            "PC2 Manager DSP GUI rollback returned selector rel183 but left unassigned rel227 changed 05->01; visually restoring Clipping does not prove byte-identical rollback",
            "Evidence tiers report PC1X Next experiments, not independently verified raw files in this repository"
        ]
    }


def inspect_frame(msg: bytes, decoded_size:int=1218) -> dict:
    parsed = decode_reported_form1_frame(msg, decoded_size)
    result = inspect_decoded_body(parsed["decoded_body"])
    result.update({
        "sysex_sha256":parsed["frame_sha256"],
        "sysex_bytes":parsed["frame_bytes"],
        "sysex_prefix_bytes":parsed["prefix_bytes"],
        "checksum_ok":parsed["checksum_verified"],
        "scope":"PC1X Next OS 1.01 validated length/packing observations; no audio test"
    })
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("sysex",type=Path)
    p.add_argument("--decoded-size",type=int,choices=(522,754,986,1218),default=1218)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    msg=read_single_sysex(args.sysex)
    result=inspect_frame(msg,args.decoded_size)
    payload=json.dumps(result,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload,encoding="utf-8")
    else:print(payload)

if __name__=="__main__":
    main()
