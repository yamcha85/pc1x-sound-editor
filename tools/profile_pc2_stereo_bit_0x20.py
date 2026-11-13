#!/usr/bin/env python3
"""Read-only PC2 GM layer flag 0x20 statistics (candidate stereo switch).

Calibrated to PC1X Next's *isolated PC2 editor* experiments:
Solar Lead layer 1: PC2 extracted 201 02->22 (PC1X candidate 297),
layer 3: 665 06->26 (PC1X candidate 761). This does NOT demonstrate
PC1X stereo operation. Program data are not modified or transmitted.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages

GM_URL = "https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
BASE=290
STRIDE=232
FLAG_RELATIVE=7
FLAG_MASK=0x20
KEYMAP_B_RELATIVE=158
KEYMAP_A_RELATIVE=162


def extract_records(programs:list[dict])->list[dict]:
    rows=[]
    for p in programs:
        raw=p["data"]
        n,rem=divmod(len(raw)-BASE,STRIDE)
        if rem or not (1<=n<=4):
            continue
        for layer in range(n):
            start=BASE+layer*STRIDE
            flag=raw[start+FLAG_RELATIVE]
            kid_b=int.from_bytes(raw[start+KEYMAP_B_RELATIVE:start+KEYMAP_B_RELATIVE+2],"big")
            kid_a=int.from_bytes(raw[start+KEYMAP_A_RELATIVE:start+KEYMAP_A_RELATIVE+2],"big")
            rows.append({
                "name":p["name"],"layer":layer+1,
                "layer_header_byte7":flag,
                "candidate_stereo_bit_0x20":bool(flag&FLAG_MASK),
                "other_header_bits":flag & ~FLAG_MASK,
                "keymap_a":kid_a, "keymap_b":kid_b,
            })
    return rows


def summarize(rows:list[dict])->dict:
    if not rows:
        raise ValueError("No valid PC2 layer rows")
    on=[r for r in rows if r["candidate_stereo_bit_0x20"]]
    off=[r for r in rows if not r["candidate_stereo_bit_0x20"]]
    def sample(group):
        c=Counter(r["keymap_b"] for r in group)
        return {
            "layers":len(group),
            "keymap_b_zero":c[0],
            "keymap_b_999_silence":c[999],
            "keymap_b_other":len(group)-c[0]-c[999],
            "top_b_ids":c.most_common(12),
            "examples":[{"program":r["name"],"layer":r["layer"],
                         "header_hex":f"{r['layer_header_byte7']:02x}",
                         "keymap_a":r["keymap_a"],"keymap_b":r["keymap_b"]}
                        for r in group[:18]]
        }
    check=[r for r in rows if r["name"] in
           ("Grand Piano","Bright Grand","5th Saw Wave","Synth Bass 1","Synth Brass 1")]
    hist=Counter(r["layer_header_byte7"] for r in rows)
    return {
        "provenance":"128 official PC2 GM Programs; not PC1X OS 1.01 hardware data",
        "layers_examined":len(rows),
        "candidate_bitmask":"0x20",
        "candidate_relative_layer_offset":7,
        "mapped_pc1x_first_layer_absolute_offset":297,
        "pc1x_four_layer_candidate_offsets":[297,529,761,993],
        "unmodified_pc2_header_byte_distribution":[
            {"value_hex":f"{k:02x}","count":v,"bit_set":bool(k&FLAG_MASK)}
            for k,v in sorted(hist.items())],
        "bit_set_group":sample(on),
        "bit_clear_group":sample(off),
        "selected_known_programs":[{"name":r["name"],"layer":r["layer"],
            "header_hex":f"{r['layer_header_byte7']:02x}",
            "flag_set":r["candidate_stereo_bit_0x20"],
            "keymap_a":r["keymap_a"],"keymap_b":r["keymap_b"]}
            for r in check],
        "interpretation_constraints":[
            "PC2 statistical correlation is not an independent controlled editor toggle",
            "Keymap B being 999 Silence or 0 is not a stereo-enable flag",
            "No PC1X OS 1.01 device echo of this bit has been reported",
            "No physical left/right audio output verified; no OS 2.02 equivalence established"
        ]
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    report=summarize(extract_records(programs))
    body=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else:print(body)


if __name__=="__main__":
    main()
