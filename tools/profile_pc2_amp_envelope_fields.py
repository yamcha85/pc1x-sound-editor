#!/usr/bin/env python3
"""Describe proposed PC2 Ampenv field offsets in the official 128 GM Program corpus.

PC1X Next isolated Ampenv fields in PC2 Manager's 1096-byte Solar Lead
extract (layer base 194). Official PC2 GM Programs use a distinct 290-byte
prefix before 232-byte layers, so this script compares RELATIVE layer
offsets only. Statistical distributions do not validate musical semantics.
No MIDI transmission, no proprietary patch exports.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from inspect_pc1x_program_layers import (
    AMPENV_RELATIVE_OFFSETS,
    PC2_ATTACK1_SAMPLED_SECONDS,
    PC2_RELEASE1_SAMPLED_SECONDS,
    PC2_ATTACK_ADJUST_SAMPLED,
    PC2_RELEASE_ADJUST_SAMPLED,
)

GM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
PREFIX=290
STRIDE=232
SAMPLES={
    "natural":{0:"OFF",1:"ON"},
    "attack_adjust":PC2_ATTACK_ADJUST_SAMPLED,
    "release_adjust":PC2_RELEASE_ADJUST_SAMPLED,
    "attack1_time":PC2_ATTACK1_SAMPLED_SECONDS,
    "release1_time":PC2_RELEASE1_SAMPLED_SECONDS,
}


def extract_layers(programs: list[dict]) -> list[dict]:
    rows=[]
    for prog in programs:
        body=prog["data"]
        n,remaining=divmod(len(body)-PREFIX,STRIDE)
        if remaining or not 1<=n<=4:
            continue
        for layer in range(n):
            start=PREFIX+layer*STRIDE
            rows.append({
                "program":prog["name"],"layer":layer+1,
                "fields":{key:body[start+rel]
                          for key,rel in AMPENV_RELATIVE_OFFSETS.items()}
            })
    return rows


def summarize(rows: list[dict]) -> dict:
    if not rows:
        raise ValueError("No matching PC2 layer records")
    fields={}
    for key,rel in AMPENV_RELATIVE_OFFSETS.items():
        histogram=Counter(row["fields"][key] for row in rows)
        fields[key]={
            "relative_layer_offset":rel,
            "distinct_raw_values":len(histogram),
            "min_raw_value":min(histogram),
            "max_raw_value":max(histogram),
            "sampled_pc2_editor_value_occurrences":[{
                "byte_unsigned":byte,"count":histogram[byte],
                "pc2_manager_display_if_exact_sample":display
            } for byte,display in SAMPLES[key].items()],
            "most_common_raw_values":[{"value":v,"count":n}
                                      for v,n in histogram.most_common(14)],
        }
    natural_counts=Counter(row["fields"]["natural"] for row in rows)
    by_natural_mode={}
    for natural_value in (0,1):
        subset=[row for row in rows if row["fields"]["natural"]==natural_value]
        by_natural_mode[str(natural_value)]={
            "layers":len(subset),
            "fields":{
                key:{
                    "zero_count":sum(row["fields"][key]==0 for row in subset),
                    "nonzero_count":sum(row["fields"][key]!=0 for row in subset),
                    "distinct_values":len(set(row["fields"][key] for row in subset))
                } for key in AMPENV_RELATIVE_OFFSETS if key!="natural"
            }
        }
    examples=[{
        "program":row["program"],"layer":row["layer"],
        "raw_envelope_fields":row["fields"]
    } for row in rows if row["program"] in
         ("Grand Piano","Bright Grand","Synth Bass 1","5th Saw Wave","Helicopter")][:18]
    return {
        "provenance":"Official Kurzweil PC2 GMRAM bank, decoded independently",
        "layer_records":len(rows),
        "prefix_bytes":PREFIX,"stride_bytes":STRIDE,
        "scope":"Descriptive statistics at relative offsets established via PC2 Manager Solar Lead experiment",
        "fields":fields,
        "by_natural_raw_value":by_natural_mode,
        "natural_raw_value_distribution":[{"raw_value":v,"count":n}
                                          for v,n in sorted(natural_counts.items())],
        "selected_program_examples":examples,
        "limits":[
            "A matching value at a relative byte does not independently prove its sound parameter meaning",
            "The PC2 GM Program format and PC2 Manager extracted-body offsets have different prefixes",
            "Ampenv Natural, Adjust and segment timing data came from separate PC2 Manager controlled edits",
            "No PC1X device tests have been performed for the five envelope candidate fields"
        ]
    }


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    report=summarize(extract_layers(programs))
    output=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(output,encoding="utf-8")
    else:print(output)


if __name__=="__main__":
    main()
