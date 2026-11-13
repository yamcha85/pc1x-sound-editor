#!/usr/bin/env python3
"""Descriptive PC2 Program layer-byte neighborhood profiling around relative 184.

The user-reported PC1X Next OS 1.01 changed decoded body offset 474 (rel.184),
but its "Filter Coarse" meaning is not established. Profile variation and
co-variation across official PC2 Program objects without assigning semantics.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from profile_pc2_keymap_field import GM_URL

BASE=290
STRIDE=232
PROFILE_OFFSETS=tuple(range(178,191))
EXAMPLES=("5th Saw Wave","Synth Brass 1","Synth Brass 2","Grand Piano",
          "Alto Sax","Finger Bass","Slap Bass 2","Flute","Helicopter","Seashore")


def layer_samples(programs:list[dict])->list[dict]:
    samples=[]
    for p in programs:
        data=p["data"]
        n,rem=divmod(len(data)-BASE,STRIDE)
        if rem or not(1<=n<=4):
            continue
        for idx in range(n):
            o=BASE+idx*STRIDE
            samples.append({
                "name":p["name"],"layer":idx+1,
                "values":{j:data[o+j] for j in PROFILE_OFFSETS}
            })
    return samples


def summarize(samples:list[dict])->dict:
    if not samples:raise ValueError("No layers")
    offsets={}
    for position in PROFILE_OFFSETS:
        freq=Counter(x["values"][position] for x in samples)
        offsets[str(position)]={
            "distinct_values":len(freq),
            "zero_count":freq[0],
            "high_bit_count":sum(n for value,n in freq.items() if value>=128),
            "most_common":[{"value":v,"count":n} for v,n in freq.most_common(7)]
        }
    grouped=defaultdict(list)
    for row in samples:
        grouped[row["values"][183]].append(row)
    group_profiles=[]
    for key,rows in sorted(grouped.items(),key=lambda kv:-len(kv[1])):
        f=Counter(r["values"][184] for r in rows)
        group_profiles.append({
            "candidate_selector_183":key,
            "layers":len(rows),
            "different_following_184_values":len(f),
            "most_common_184_values":[{"value":v,"count":n} for v,n in f.most_common(8)],
            "example_programs":[{"name":r["name"],"layer":r["layer"]} for r in rows[:8]]
        })
    anchors=[
        {"name":r["name"],"layer":r["layer"],
         "offsets_180_to_188":[{"relative_offset":i,"hex":f"{r['values'][i]:02x}"}
                               for i in range(180,189)]}
        for r in samples if r["name"] in EXAMPLES
    ]
    return {
        "status":"Statistical neighborhood study only; no DSP parameter mapping demonstrated",
        "source":"Official Kurzweil PC2 GMRAM bank",
        "candidate_layer_records":len(samples),
        "offsets":offsets,
        "grouped_by_relative_offset_183":group_profiles,
        "selected_program_byte_neighborhoods":anchors[:25],
        "scope_limits":[
            "Offset 184 is a filter-coarse hypothesis, not a confirmed parameter",
            "Offset 183 may be a selector but frequency distributions alone cannot establish its meaning",
            "Conversion of 0xF4 to signed -12 is mathematical only, not semitones or Hertz",
            "This is PC2 data; PC1X OS 1.01 evidence is external and OS 2.02 remains untested"
        ]
    }


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path)
    args=ap.parse_args()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    report=summarize(layer_samples(programs))
    payload=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(payload,encoding="utf-8")
    else:print(payload)

if __name__=="__main__":
    main()
