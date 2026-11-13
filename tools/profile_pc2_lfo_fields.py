#!/usr/bin/env python3
"""Independently profile LFO1/LFO2 candidate fields in official PC2 GM Programs.

The editor-to-offset mapping is reported by PC1X Next for Solar Lead.
This script measures distributions in 128 real official PC2 GM Programs,
giving independent STAT_PC2 structural evidence without claiming sound,
the complete frequency conversion, or PC1X device compatibility.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from inspect_lfo_fields import load_reference

GM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
PREFIX=290
STRIDE=232
NATURAL_REL=72


def extract_records(programs:list[dict], reference:dict)->list[dict]:
    offsets=[item["relative_layer_offset"] for item in reference["controls"]]
    result=[]
    for prog in programs:
        body=prog["data"]
        n,remaining=divmod(len(body)-PREFIX,STRIDE)
        if remaining or not 1<=n<=4:
            continue
        for i in range(n):
            start=PREFIX+STRIDE*i
            result.append({
                "name":prog["name"],"layer":i+1,
                "natural":body[start+NATURAL_REL],
                "values":{offset:body[start+offset] for offset in offsets}
            })
    return result


def summarize(rows:list[dict],reference:dict)->dict:
    if not rows:
        raise ValueError("No official PC2 Program layer records")
    fields={}
    for ctrl in reference["controls"]:
        rel=ctrl["relative_layer_offset"]
        histogram=Counter(row["values"][rel] for row in rows)
        ctrl_samples=[ctrl["reference"],*ctrl["variants"]]
        fields[ctrl["id"]]={
            "pc2_manager_label":ctrl["label"],
            "relative_layer_offset":rel,
            "pc1x_os101_first_layer_offset_candidate":290+rel,
            "observed_distinct_raw_values":len(histogram),
            "raw_min":min(histogram),
            "raw_max":max(histogram),
            "raw_zero_count":histogram[0],
            "top_raw_values":[{"hex":f"{v:02X}","count":n}
                              for v,n in histogram.most_common(12)],
            "counts_for_exact_pc2_manager_editor_samples":[
                {"hex":sample["hex"],"pc2_editor_display":sample["display"],
                 "official_pc2_gm_occurrences":histogram[sample["raw"]]}
                for sample in ctrl_samples
            ],
            "natural_by_raw_zero":[
                {"natural":natural,
                 "records":sum(row["natural"]==natural for row in rows),
                 "field_zero":sum(row["natural"]==natural and row["values"][rel]==0
                                  for row in rows)}
                for natural in (0,1)
            ]
        }
    return {
        "source":"Official Kurzweil PC2 GMRAM 128 General MIDI Program objects",
        "evidence_level":"STAT_PC2; reported LFO control semantics originate separately from PC2 Manager controlled editor experiments",
        "layer_records":len(rows),
        "group_a_relative_offsets":[48,49,50,51,52],
        "group_b_relative_offsets":[56,57,58,59,60],
        "groups_distance_bytes":8,
        "fields":fields,
        "raw_combinations":{
            "lfo2_rate_control_00_and_max_rate_00":sum(
                row["values"][56]==0 and row["values"][58]==0 for row in rows),
            "lfo2_rate_control_00_and_max_rate_nonzero":sum(
                row["values"][56]==0 and row["values"][58]!=0 for row in rows),
            "lfo2_rate_control_nonzero_and_max_rate_00":sum(
                row["values"][56]!=0 and row["values"][58]==0 for row in rows)
        },
        "selected_program_samples":[
            {"name":r["name"],"layer":r["layer"],
             "lfo1":[r["values"][k] for k in (48,49,50,51,52)],
             "lfo2":[r["values"][k] for k in (56,57,58,59,60)]}
            for r in rows if r["name"] in ("Grand Piano","Synth Bass 1","5th Saw Wave","Helicopter")][:18],
        "limitations":[
            "Official PC2 GM raw distributions alone do not confirm musical behavior",
            "The full LFO Rate Hz conversion and frequency breakpoint are unknown",
            "Rate Control may be a modulation source selector, not a synch signal",
            "No Depth/Sync or routing destination parameter was identified in these ten isolated editor controls",
            "No PC1X OS 1.01 LFO fields written, echoed or audio-tested",
            "No OS 2.02 Program format equivalence established"
        ]
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    ref=load_reference()
    programs=[parse_program(message) for message in get_messages(download(GM_URL))]
    report=summarize(extract_records(programs,ref),ref)
    output=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(output,encoding="utf-8")
    else:
        print(output)


if __name__=="__main__":
    main()
