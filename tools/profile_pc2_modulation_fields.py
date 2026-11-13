#!/usr/bin/env python3
"""Profile PC2 editor-isolated modulation and FUN1 candidate offsets in GM Programs.

The 9 meanings and editor labels are from PC1X Next's isolated PC2 Manager
Solar Lead experiment. This independent 128 GM Program corpus provides only
raw-byte distributions and correlations, not PC1X DSP/audio validation.
No patch writes or copyrighted Program exports.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from inspect_modulation_fields import load_reference

GM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
BASE=290
STRIDE=232
NATURAL_REL=72
FILTER_SRC_REL=188
FILTER_DEPTH_REL=189
PITCH_SRC_REL=172
PITCH_DEPTH_REL=173
AMP_SRC_REL=220
AMP_DEPTH_REL=221
FUN_FUNCTION_REL=39
FUN_INPUT_A_REL=40
FUN_INPUT_B_REL=41


def extract_records(programs:list[dict],reference:dict)->list[dict]:
    rels=[f["relative_layer_offset"] for f in reference["controls"]]
    out=[]
    for prog in programs:
        body=prog["data"]
        count,rem=divmod(len(body)-BASE,STRIDE)
        if rem or not (1<=count<=4):
            continue
        for i in range(count):
            base=BASE+STRIDE*i
            out.append({
                "program":prog["name"],"layer":i+1,
                "natural":body[base+NATURAL_REL],
                "raw":{rel:body[base+rel] for rel in rels},
            })
    return out


def summarize(rows:list[dict],reference:dict)->dict:
    if not rows:
        raise ValueError("No candidate PC2 layer records")
    stats={}
    for control in reference["controls"]:
        rel=control["relative_layer_offset"]
        hist=Counter(row["raw"][rel] for row in rows)
        samples=[control["original_value"],*control["isolated_variants"]]
        stats[control["id"]]={
            "editor_page":control["editor_page"],"editor_control":control["editor_control"],
            "relative_layer_offset":rel,
            "pc1x_first_layer_offset_candidate":BASE+rel,
            "distinct_raw_values":len(hist),
            "raw_zero_occurrences":hist[0],
            "raw_min":min(hist),
            "raw_max":max(hist),
            "top_raw_values":[{"raw":raw,"hex":f"{raw:02X}","count":n}
                              for raw,n in hist.most_common(12)],
            "exact_pc2_editor_samples_in_corpus":[
                {"raw":p["raw"],"hex":p["hex"],"display":p["label"],"count":hist[p["raw"]]}
                for p in samples
            ],
            "counts_by_natural":{
                str(v):{
                    "layer_records":sum(row["natural"]==v for row in rows),
                    "raw_zero_occurrences":sum(row["natural"]==v and row["raw"][rel]==0 for row in rows)
                } for v in (0,1)
            },
        }
    sources=Counter(row["raw"][FILTER_SRC_REL] for row in rows)
    lfo1_rows=[r for r in rows if r["raw"][FILTER_SRC_REL]==114]
    def combo(where,group):
        return sum(1 for row in group if where(row))
    return {
        "source":"128 official Kurzweil PC2 GM Program objects, candidate 232-byte layers",
        "evidence_tier":"STAT_PC2 raw correlations; editor semantic attribution comes from separate PC2 Manager experiment",
        "layers":len(rows),
        "field_histograms":stats,
        "source1_filter_LFO1":{
            "raw_source_code":114,"raw_source_hex":"72",
            "layers_using_code":sources[114],
            "distinct_depth_raw":len({r["raw"][FILTER_DEPTH_REL] for r in lfo1_rows}),
            "depth_raw_top":[{"raw":v,"hex":f"{v:02X}","count":n}
                             for v,n in Counter(r["raw"][FILTER_DEPTH_REL] for r in lfo1_rows).most_common(15)],
            "pc2_editor_target_page":"Frequency (2POLE LOWPASS), DSP1; this is NOT a globally encoded destination ID",
        },
        "controls_zero_cooccurrence":{
            "pitch_source1_zero_depth1_zero":combo(lambda r:r["raw"][PITCH_SRC_REL]==0 and r["raw"][PITCH_DEPTH_REL]==0,rows),
            "pitch_source1_nonzero_depth1_zero":combo(lambda r:r["raw"][PITCH_SRC_REL]!=0 and r["raw"][PITCH_DEPTH_REL]==0,rows),
            "pitch_source1_zero_depth1_nonzero":combo(lambda r:r["raw"][PITCH_SRC_REL]==0 and r["raw"][PITCH_DEPTH_REL]!=0,rows),
            "amp_source1_zero_depth1_zero":combo(lambda r:r["raw"][AMP_SRC_REL]==0 and r["raw"][AMP_DEPTH_REL]==0,rows),
        },
        "lfo1_filter_program_examples":[
            {"program":r["program"],"layer":r["layer"],"source1_hex":"72",
             "depth_raw_hex":f"{r['raw'][FILTER_DEPTH_REL]:02X}"}
            for r in lfo1_rows[:18]],
        "cautions":[
            "Sampled PC2 Manager Filter Depth cents labels cannot be extrapolated to all raw depths",
            "No standalone destination selector ID was found; page/DSP location supplies the target context",
            "No PC1X OS 1.01 hardware echo/audio effect measured for modulation fields",
            "No PC1X OS 2.02 Program layout compatibility established",
            "When Source2 is displayed, its Depth is a source-selector and was not independently edited in this experiment",
        ]
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    ref=load_reference()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    report=summarize(extract_records(programs,ref),ref)
    output=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(output,encoding="utf-8")
    else:print(output)


if __name__=="__main__":
    main()
