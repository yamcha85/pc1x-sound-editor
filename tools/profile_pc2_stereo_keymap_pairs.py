#!/usr/bin/env python3
"""Compare the two potential keymap identifiers in official PC2 GM Program layers.

Stereo interpretation of relative offsets 158-159 and 162-163 was reported
from isolated PC2 editor changes. This script offers an independent corpus
check of the *values*, not a hardware proof of stereo activation or Left/Right.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path
from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from profile_pc2_keymap_field import DOCUMENTED_KEYMAPS

GM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
BASE=290
STRIDE=232


def records_from_programs(programs: list[dict])->list[dict]:
    result=[]
    for obj in programs:
        data=obj["data"]
        n, remainder=divmod(len(data)-BASE,STRIDE)
        if remainder!=0 or not (1 <= n <= 4):
            continue
        for i in range(n):
            start=BASE+i*STRIDE
            a_hi,a_lo=data[start+162:start+164]
            b_hi,b_lo=data[start+158:start+160]
            result.append({
                "name":obj["name"],
                "layer":i+1,
                "selector_a_unsigned16":(a_hi<<8)|a_lo,
                "selector_b_unsigned16":(b_hi<<8)|b_lo,
                "selector_a_high":a_hi,
                "selector_b_high":b_hi,
            })
    return result


def analyze_records(records:list[dict])->dict:
    if not records:
        raise ValueError("No layers")
    out={
        "status":"PC2 descriptive corpus evidence; no assignment of left/right or stereo activation",
        "layer_records":len(records),
        "candidate_fields":{
            "A":{"relative_offsets":[162,163],"first_layer_absolute":[452,453]},
            "B":{"relative_offsets":[158,159],"first_layer_absolute":[448,449]}
        },
        "same_16bit_value_in_both_fields":sum(
            r["selector_a_unsigned16"]==r["selector_b_unsigned16"] for r in records),
        "different_16bit_value_in_fields":sum(
            r["selector_a_unsigned16"]!=r["selector_b_unsigned16"] for r in records),
        "both_zero":sum(r["selector_a_unsigned16"]==0 and r["selector_b_unsigned16"]==0 for r in records),
        "different_named_program_examples":[],
        "observations":{},
        "interpretation_limits":[
            "A value matching a documented keymap ID does not establish which stereo channel it belongs to.",
            "The keymap B field has only controlled PC2 editor evidence; no PC1X hardware echo test.",
            "A separate stereo enable flag is not identified.",
            "This project does not have the raw controlled PC2 editor dumps or actual PC1X dumps."
        ]
    }
    for label in ("a","b"):
        values=[r[f"selector_{label}_unsigned16"] for r in records]
        c=Counter(values)
        out["observations"][label]={
            "distinct_ids":len(c),
            "min":min(values),"max":max(values),
            "zero_count":c[0],
            "high_byte_histogram":[{"value":k,"count":v} for k,v in sorted(
                Counter(r[f"selector_{label}_high"] for r in records).items())],
            "matches_subset_of_documented_PC2_keymap_ids":sum(v in DOCUMENTED_KEYMAPS for v in values),
            "top_12":[{"id":k,"count":n,"pc2_keymap_name":DOCUMENTED_KEYMAPS.get(k)}
                      for k,n in c.most_common(12)]
        }
    for r in records:
        if r["selector_a_unsigned16"]!=r["selector_b_unsigned16"]:
            out["different_named_program_examples"].append({
                "name":r["name"],"layer":r["layer"],
                "a":r["selector_a_unsigned16"],"b":r["selector_b_unsigned16"],
                "a_manual_name":DOCUMENTED_KEYMAPS.get(r["selector_a_unsigned16"]),
                "b_manual_name":DOCUMENTED_KEYMAPS.get(r["selector_b_unsigned16"])
            })
            if len(out["different_named_program_examples"])>=20:
                break
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    report=analyze_records(records_from_programs(programs))
    payload=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(payload,encoding="utf-8")
    else:print(payload)

if __name__=="__main__":
    main()
