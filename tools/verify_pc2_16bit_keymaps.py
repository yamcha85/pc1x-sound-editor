#!/usr/bin/env python3
"""Test a proposed 16-bit big-endian PC2 layer keymap ID at offsets 162-163.

The PC2 manual lists keymap numbers 174/177 and 999 (Silence). Results are
observations on official PC2 Program dumps, NOT a validated PC1X codec.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from profile_pc2_keymap_field import records_from_programs, GM_URL

REFERENCES={174:"Sawtooth Wave",175:"Saw Wave Dull",176:"Saw Wave Duller",
            177:"Saw Wave Dullest",178:"Triangle Wave",179:"Square Wave",
            203:"Distorted Guitar",210:"EBass1 Finger",214:"EBass2 Finger",
            215:"EBass Slap",999:"Silence"}

def analyze_records(records:list[dict])->dict:
    if not records: raise ValueError("No records")
    groups={}
    ids=[]
    for r in records:
        high=r["byte_162"]
        low=r["byte_163"]
        kid=high*256+low
        ids.append(kid)
        groups.setdefault(high,[]).append({
            "program":r["name"],"layer":r["layer"],
            "high":high,"low":low,"id_be16":kid,
            "documented_pc2_keymap":REFERENCES.get(kid),
            "next_byte_164":r["byte_164"],
        })
    return {
        "candidate_field":"PC2 relative layer bytes 162-163 / PC1X layer1 absolute offsets 452-453",
        "byte_order_hypothesis":"big-endian unsigned 16bit; needs independent reference check",
        "total_layer_records":len(records),
        "high_byte_distribution":[{"high":v,"count":n} for v,n in sorted(Counter(r["byte_162"] for r in records).items())],
        "combined_id_range":[min(ids),max(ids)],
        "number_of_distinct_ids":len(set(ids)),
        "number_of_reference_id_matches":sum(k in REFERENCES for k in ids),
        "presence_of_documented_keymap_999": [
            row for row in groups.get(3,[]) if row["id_be16"]==999
        ],
        "high_byte_one_examples": groups.get(1,[])[:15],
        "high_byte_three_examples": groups.get(3,[]),
        "sawtooth_and_bass_examples":[
            row for high in groups for row in groups[high]
            if row["id_be16"] in (174,177,203,214,215)
        ][:35],
        "next_byte_164_always_zero":all(r["byte_164"]==0 for r in records),
        "limitations":[
            "ID 999 and waveform names come from the PC2 manual, not from a PC1X dump",
            "No proof yet that PC1X OS 1.01 stores the high byte at offset 452",
            "Byte equality and declared IDs are structural observations, not device audio validation",
        ]
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    report=analyze_records(records_from_programs(programs))
    body=json.dumps(report,indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else:print(body)

if __name__=="__main__":
    main()
