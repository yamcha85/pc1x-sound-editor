#!/usr/bin/env python3
"""Profile Ampenv Loop/Count candidate byte 103 in official PC2 GM layers.

The Loop meaning of the raw byte was derived from externally reported PC2
Manager isolated controls; this script independently measures raw value
distribution on genuine PC2 GM Program objects. Does not transmit SysEx.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from inspect_ampenv_loop import decode_ampenv_loop_byte

GM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
BASE=290
STRIDE=232
LOOP_REL=103
NATURAL_REL=72
UNASSIGNED_REL=116


def extract_records(programs:list[dict])->list[dict]:
    out=[]
    for prog in programs:
        data=prog["data"]
        n,rem=divmod(len(data)-BASE,STRIDE)
        if rem or not (1<=n<=4):
            continue
        for i in range(n):
            start=BASE+i*STRIDE
            out.append({
                "program":prog["name"],"layer":i+1,
                "natural":data[start+NATURAL_REL],
                "loop_byte":data[start+LOOP_REL],
                "unassigned_116":data[start+UNASSIGNED_REL]
            })
    return out


def summarize(rows:list[dict])->dict:
    if not rows:
        raise ValueError("No official PC2 Program layer records")
    full=Counter(r["loop_byte"] for r in rows)
    low=Counter(r["loop_byte"]&7 for r in rows)
    high=Counter(r["loop_byte"]>>3 for r in rows)
    label_counts=Counter(decode_ampenv_loop_byte(r["loop_byte"])["sampled_code_status"] for r in rows)
    natural={}
    for n in (0,1):
        group=[r for r in rows if r["natural"]==n]
        natural[str(n)]={
            "layer_records":len(group),
            "loop_raw_zero":sum(r["loop_byte"]==0 for r in group),
            "loop_low_three_bits_nonzero":sum(bool(r["loop_byte"]&7) for r in group),
            "count_upper_bits_nonzero":sum(bool(r["loop_byte"]>>3) for r in group),
            "unknown_selector_code_04":sum((r["loop_byte"]&7)==4 for r in group),
        }
    return {
        "source":"Official Kurzweil PC2 GMRAM.zip; 128 Program SysEx, 293 candidate layers expected",
        "evidence_level":"STAT_PC2 only; PC2 Manager control semantics externally reported",
        "records":len(rows),
        "candidate_relative_layer_offset":LOOP_REL,
        "candidate_first_layer_pc1x_offset":393,
        "full_raw_hex_distribution":[{"hex":f"{v:02X}","count":n,
              "selector_bits":v&7,"upper_count_code":v>>3,
              "observed_full_byte_in_editor":decode_ampenv_loop_byte(v)["complete_byte_observed_in_pc2_editor"]}
            for v,n in sorted(full.items())],
        "low_three_bit_selector_distribution":[{"code":v,"count":n,
             "editor_label_if_known":decode_ampenv_loop_byte(v)["loop_label_if_sampled"]}
             for v,n in sorted(low.items())],
        "upper_bit_counter_distribution":[{"code":v,"count":n,
             "editor_label_if_known":decode_ampenv_loop_byte(v<<3)["counter_label_if_sampled"]}
             for v,n in sorted(high.items())],
        "unknown_selector_04_occurrences":low[4],
        "upper_count_code_over_3_occurrences":sum(n for k,n in high.items() if k>3),
        "editor_sample_exact_match_status_histogram":dict(label_counts),
        "grouped_by_natural":natural,
        "unassigned_116_nonzero_count":sum(r["unassigned_116"]!=0 for r in rows),
        "selected_program_examples":[
            {"program":r["program"],"layer":r["layer"],
             "natural":r["natural"],"raw_loop_hex":f"{r['loop_byte']:02X}",
             "selector":r["loop_byte"]&7,"upper_count_code":r["loop_byte"]>>3}
            for r in rows if r["program"] in
            ("Grand Piano","Bright Grand","5th Saw Wave","Synth Bass 1","Helicopter")][:20],
        "limits":[
            "STAT_PC2 distribution does not validate the editor control for every raw code",
            "0x04 selector code and upper count codes beyond 3 have no evidenced PC2 editor labels",
            "No PC1X OS 1.01 Loop/Count write, echo or audio validation",
            "No assumption of OS 2.02 Program compatibility"
        ]
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    report=summarize(extract_records(programs))
    payload=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(payload,encoding="utf-8")
    else: print(payload)


if __name__=="__main__":
    main()
