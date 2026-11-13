#!/usr/bin/env python3
"""Independently profile thirteen Ampenv field candidates in official PC2 GM.

Field labels and sampled editor values originate from PC1X Next's PC2 Manager
Solar Lead Natural OFF A/B experiments. Official GM SysEx is a second data
source for structure/variation only, not a proof of parameter behavior.
No SysEx writes and no copyrighted Program payloads in the report.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from inspect_ampenv_segments import load_reference

GM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
PREFIX=290
STRIDE=232
NATURAL_REL=72
UNKNOWN_REL=116

def extract_records(programs: list[dict], reference: dict) -> list[dict]:
    offsets=[f["relative_layer_offset"] for f in reference["field_entries"]]
    rows=[]
    for prog in programs:
        blob=prog["data"]
        count,mod=divmod(len(blob)-PREFIX,STRIDE)
        if mod or not (1<=count<=4):
            continue
        for i in range(count):
            start=PREFIX+i*STRIDE
            rows.append({
                "name":prog["name"],"layer":i+1,
                "natural":blob[start+NATURAL_REL],
                "fields":{offset:blob[start+offset] for offset in offsets},
                "unassigned_116":blob[start+UNKNOWN_REL],
            })
    return rows


def summarize(rows: list[dict], reference: dict) -> dict:
    if not rows:
        raise ValueError("No official PC2 Program layers to profile")
    result={}
    for field in reference["field_entries"]:
        rel=field["relative_layer_offset"]
        values=Counter(row["fields"][rel] for row in rows)
        samples=[field["reference"],*field["isolated_variants"]]
        result[field["id"]]={
            "name_in_pc2_manager":field["label"],
            "relative_layer_offset":rel,
            "pc1x_first_layer_offset_candidate":290+rel,
            "distinct_raw_values":len(values),
            "min_raw":min(values),
            "max_raw":max(values),
            "zero_count":values[0],
            "baseline_value_count":values[field["reference"]["byte"]],
            "sampled_editor_values":[{
                "raw_byte":x["byte"],"hex":x["hex"],
                "pc2_manager_display":x["display"],
                "pc2_gm_occurrences":values[x["byte"]],
            } for x in samples],
            "most_common_raw":[{"raw":b,"count":n} for b,n in values.most_common(10)],
            "counts_by_natural_flag":{
                str(state):{
                    "records":sum(r["natural"]==state for r in rows),
                    "raw_zero_count":sum(r["natural"]==state and r["fields"][rel]==0 for r in rows),
                    "distinct_values":len({r["fields"][rel] for r in rows if r["natural"]==state}),
                } for state in (0,1)
            }
        }
    tail=Counter(row["unassigned_116"] for row in rows)
    known=Counter(row["natural"] for row in rows)
    return {
        "status":"STAT_PC2 only; no device tests of Ampenv segments on PC1X",
        "source":"Official Kurzweil PC2 GMRAM bank (128 Program objects)",
        "reference":"PC1X Next PC2 Manager Natural OFF 13-field handoff, locally verified 39 variants",
        "layers_profiled":len(rows),
        "natural_value_distribution":[{"value":v,"count":n} for v,n in sorted(known.items())],
        "fields":result,
        "unassigned_relative_116":{
            "absolute_pc1x_first_layer_offset_candidate":406,
            "distinct_raw_values":len(tail),
            "zero_count":tail[0],
            "most_common":[{"value":v,"count":n} for v,n in tail.most_common(15)],
            "semantic_status":"UNASSIGNED; do not label as Release 3 level"
        },
        "interpretation_limits":[
            "Names come from PC2 Manager's isolated user-supplied experiment, not inferred from GM statistics",
            "A raw zero in a Program does not prove the DSP's actual time is zero",
            "PC2 extracted offsets use a different baseline from PC2 GM Program objects",
            "No PC1X OS 1.01 writing or audible measurement for these 13 candidate fields",
            "OS 2.02 Program layout not validated"
        ],
    }


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    ref=load_reference()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    report=summarize(extract_records(programs,ref),ref)
    content=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(content,encoding="utf-8")
    else:
        print(content)

if __name__=="__main__":
    main()
