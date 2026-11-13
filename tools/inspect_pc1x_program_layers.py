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

COMMON = 290
STRIDE = 232
FIELD_KEYMAP_HIGH = 162
FIELD_KEYMAP_LOW = 163
FIELD_FILTER_CANDIDATE = 184


def inspect_decoded_body(data: bytes) -> dict:
    if len(data) < COMMON + STRIDE:
        raise ValueError("Body too short for candidate layer structure")
    layers, remainder = divmod(len(data)-COMMON, STRIDE)
    if remainder != 0 or not (1 <= layers <= 4):
        raise ValueError("Decoded body is not one of the PC2-compatible 1..4 layer sizes")
    fields = []
    for i in range(layers):
        start = COMMON + i*STRIDE
        high, low = data[start+FIELD_KEYMAP_HIGH:start+FIELD_KEYMAP_LOW+1]
        keymap_id = (high<<8) | low
        candidate = data[start+FIELD_FILTER_CANDIDATE]
        fields.append({
            "layer":i+1, "relative_layer_base":start,
            "keymap_id_candidate":{
                "high_offset":start+FIELD_KEYMAP_HIGH,
                "low_offset":start+FIELD_KEYMAP_LOW,
                "high":high, "low":low,
                "value_unsigned16_be":keymap_id,
                "name_in_official_pc2_manual_subset":DOCUMENTED_KEYMAPS.get(keymap_id),
                "evidence_status":"PC2 reference confirmed, PC1X semantics require validation"
            },
            "filter_coarse_candidate":{
                "offset":start+FIELD_FILTER_CANDIDATE,
                "raw_u8":candidate,
                "if_signed_twos_complement":candidate if candidate<128 else candidate-256,
                "evidence_status":"byte was retained by PC1X Next on OS 1.01; meaning and units unverified"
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
            "Signed-byte reading of offset 184 is a numerical hypothesis, not a semitone/Hz scale"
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
