#!/usr/bin/env python3
"""Correlate reported PC1X OS 1.01 offsets with independently decoded PC2 data.

This is statistical cross-model support, not semantic proof of "keymap",
"filter", or PC1X OS 2.02 compatibility. Does not emit MIDI data.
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
COMMON = 290
LAYER_STRIDE = 232
RELATIVE_FIELDS = {
    "pc1x_byte_453_candidate_keymap": {"relative": 163, "observed_values": [174,177]},
    "pc1x_byte_474_candidate_filter": {"relative": 184, "observed_values": [0xf4,0]},
}


def profile_programs(programs: list[dict]) -> dict:
    records=[]
    for prog in programs:
        payload=prog["data"]
        if len(payload) < COMMON+LAYER_STRIDE:
            continue
        n=(len(payload)-COMMON)//LAYER_STRIDE
        if len(payload)!=COMMON+n*LAYER_STRIDE or not (1<=n<=4):
            continue
        for layer in range(n):
            start=COMMON + layer*LAYER_STRIDE
            records.append({
                "name": prog["name"], "layer_number":layer+1,
                "offset_163":payload[start+163],
                "offset_184":payload[start+184],
            })
    summary={}
    for label,definition in RELATIVE_FIELDS.items():
        field="offset_"+str(definition["relative"])
        dist=Counter(rec[field] for rec in records)
        summary[label]={
            "relative_layer_offset":definition["relative"],
            "absolute_layer1_offset":COMMON+definition["relative"],
            "distinct_pc2_values":len(dist),
            "counts_for_pc1x_observed_values":[
                {"value_decimal":n,"value_hex":f"{n:02x}","pc2_count":dist[n],
                 "example_programs":[{"name":r["name"],"layer":r["layer_number"]}
                                     for r in records if r[field]==n][:8]}
                for n in definition["observed_values"]
            ],
            "most_common_pc2_values":[{"value":n,"count":count}
                                      for n,count in dist.most_common(12)]
        }
    pair_dist=Counter((r["offset_163"],r["offset_184"]) for r in records)
    return {
        "note":"PC2 GM observations are independent from user-reported PC1X Next tests; matching values do not prove parameter functions",
        "pc2_programs":len(programs),
        "candidate_layer_records":len(records),
        "fields":summary,
        "observed_pc1x_field_pair_pc2_cooccurrence":[
            {"relative_163":a,"relative_184":b,"pc2_layer_records":pair_dist[(a,b)],
             "matching_programs":[{"name":r["name"],"layer":r["layer_number"]}
                                  for r in records
                                  if r["offset_163"]==a and r["offset_184"]==b][:8]}
            for a,b in ((174,0xf4),(177,0xf4),(174,0),(177,0))
        ],
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    report=profile_programs(programs)
    body=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else:
        print(body)


if __name__=="__main__":
    main()
