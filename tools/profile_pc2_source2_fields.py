#!/usr/bin/env python3
"""Profile Source2 selector/Depth-source/Min/Max candidates in official PC2 GM.

PC1X Next identified 12 bytes via PC2 Manager Solar Lead isolated edits.
This program independently profiles the SAME RELATIVE layer offsets in the
official 128 GM Program corpus, without deriving audio semantics, rewriting
Program bytes or generalizing numeric codes.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from inspect_source2_fields import load_reference

GM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
BASE=290
STRIDE=232
NATURAL_REL=72
GROUP_REL={"pitch":(174,175,176,177),
           "filter":(190,191,192,193),
           "amp":(222,223,224,225)}


def extract_records(programs:list[dict],reference:dict)->list[dict]:
    rels=[x["relative_layer_offset"] for x in reference["controls"]]
    rows=[]
    for p in programs:
        body=p["data"]
        layers,remainder=divmod(len(body)-BASE,STRIDE)
        if remainder or not 1<=layers<=4:
            continue
        for i in range(layers):
            base=BASE+i*STRIDE
            rows.append({
                "program":p["name"],"layer":i+1,
                "natural":body[base+NATURAL_REL],
                "bytes":{rel:body[base+rel] for rel in rels}
            })
    return rows


def summarize(rows:list[dict],reference:dict)->dict:
    if not rows:
        raise ValueError("No official PC2 GM Program layer records found")
    stats={}
    for x in reference["controls"]:
        rel=x["relative_layer_offset"]
        hist=Counter(row["bytes"][rel] for row in rows)
        samples=[x["baseline"],*x["variants"]]
        stats[x["id"]]={
            "control":x["editor_control"],
            "editor_page":x["editor_page"],
            "relative_layer_offset":rel,
            "pc1x_first_layer_offset_candidate":290+rel,
            "distinct_raw_values":len(hist),
            "raw_zero_count":hist[0],
            "min_raw":min(hist),
            "max_raw":max(hist),
            "top_raw_values":[{"raw_hex":f"{v:02X}","count":n}
                              for v,n in hist.most_common(10)],
            "exact_editor_sample_counts":[
                {"hex":s["hex"],"display":s["display"],"count":hist[s["raw"]]}
                for s in samples],
            "count_by_natural":{
                str(n):{"records":sum(row["natural"]==n for row in rows),
                        "zero_count":sum(row["natural"]==n and row["bytes"][rel]==0 for row in rows)}
                for n in (0,1)
            }
        }
    groups={}
    for name,(depth,minval,maxval,source) in GROUP_REL.items():
        off=[r for r in rows if r["bytes"][source]==0]
        nonoff=[r for r in rows if r["bytes"][source]!=0]
        groups[name]={
            "field_offsets":{"depth_source":depth,"min_depth":minval,"max_depth":maxval,"source2":source},
            "source2_raw_zero_records":len(off),
            "source2_nonzero_records":len(nonoff),
            "source2_off_but_any_other_quartet_field_nonzero":
                sum(any(row["bytes"][k]!=0 for k in (depth,minval,maxval)) for row in off),
            "source2_off_but_depth_source_nonzero":
                sum(row["bytes"][depth]!=0 for row in off),
            "source2_off_but_min_nonzero":
                sum(row["bytes"][minval]!=0 for row in off),
            "source2_off_but_max_nonzero":
                sum(row["bytes"][maxval]!=0 for row in off),
            "source2_nonzero_and_depth_source_zero":
                sum(row["bytes"][depth]==0 for row in nonoff),
            "source2_code_70_FUN1_count":
                sum(row["bytes"][source]==112 for row in rows),
            "source2_code_72_LFO1_count":
                sum(row["bytes"][source]==114 for row in rows),
        }
    return {
        "source":"Official Kurzweil PC2 GMRAM.zip, 128 Program objects",
        "evidence_level":"STAT_PC2: descriptive raw-byte distributions independently of PC2 Manager editor",
        "layers":len(rows),
        "field_order_in_each_group":["Depth selector","Min Depth","Max Depth","Source2"],
        "relative_offsets":GROUP_REL,
        "field_statistics":stats,
        "group_cooccurrence":groups,
        "important_limits":[
            "Different units/scales per page; statistical value frequencies do not prove cents/dB codecs",
            "Source2 OFF still allows editor storage, but no audible effect is established",
            "Only controlled PC2 Manager edits ground source labels and per-page meanings",
            "No complete raw encoding for negative or outside-sample Min/Max",
            "No PC1X OS1.01 device write/echo/audio test for any new Source2 fields",
            "Amp quartet in layer4 was outside previously compared 206 PC2/PC1X baseline bytes",
            "No OS2.02 Program compatibility verified"
        ]
    }


def main()->None:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    reference=load_reference()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    report=summarize(extract_records(programs,reference),reference)
    out=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(out,encoding="utf-8")
    else:
        print(out)


if __name__=="__main__":
    main()
