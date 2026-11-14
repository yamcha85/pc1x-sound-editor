#!/usr/bin/env python3
"""Independently profile PC2 GM pair (DSP1 rel183, Clipping-related rel227).

This is STAT_PC2 only: the PC2 Manager 1.1 Solar Lead controlled experiment
mapped DSP1 02/03/04 to 2POLE/BANDPASS/NOTCH and under DSP1=02 Clipping
05=Medium, 06=None. In prior GUI rollback DSP1=02 with rel227=01 still
displayed Medium. Thus even correlations in GM must NOT be used to assign
a universal clipping enum; no PC1X audio or write test was performed.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages

GM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
BASE=290
STRIDE=232
DSP1=183
CLIP=227
NATURAL=72


def collect_layers(programs:list[dict])->list[dict]:
    rows=[]
    for p in programs:
        data=p["data"]
        n,rem=divmod(len(data)-BASE,STRIDE)
        if rem or not 1<=n<=4:continue
        for i in range(n):
            start=BASE+i*STRIDE
            rows.append({
                "program":p["name"],"layer":i+1,
                "dsp1":data[start+DSP1],
                "clipping_related":data[start+CLIP],
                "natural":data[start+NATURAL],
            })
    return rows


def summarize(rows:list[dict])->dict:
    if not rows:raise ValueError("No official PC2 GM layer records")
    pair=Counter((r["dsp1"],r["clipping_related"]) for r in rows)
    algs=Counter(r["dsp1"] for r in rows)
    clip=Counter(r["clipping_related"] for r in rows)
    by_dsp={}
    for code in (2,3,4):
        group=[r for r in rows if r["dsp1"]==code]
        h=Counter(r["clipping_related"] for r in group)
        by_dsp[f"{code:02X}"]={
            "pc2_manager_editor_label_sample":{2:"2POLE LOWPASS",3:"BANDPASS FILT",4:"NOTCH FILTER"}[code],
            "layer_records":len(group),
            "distinct_rel227_codes":len(h),
            "counts_rel227_raw_01":h[1],
            "counts_rel227_raw_05":h[5],
            "counts_rel227_raw_06":h[6],
            "top_rel227_codes":[{"hex":f"{key:02X}","count":count} for key,count in h.most_common(12)],
            "natural_on_raw_values":[
                {"hex":f"{raw:02X}","count":count}
                for raw,count in Counter(r["clipping_related"] for r in group if r["natural"]==1).most_common(8)
            ],
            "examples":[{"program":r["program"],"layer":r["layer"],"clip_raw_hex":f"{r['clipping_related']:02X}"}
                        for r in group[:5]],
        }
    return {
        "evidence_tier":"STAT_PC2 raw distributions; exact display labels only from prior isolated PC2 Manager GUI tests",
        "corpus":"128 official Kurzweil PC2 GM Program messages",
        "layer_records":len(rows),
        "relative_dsp1":DSP1,
        "relative_clipping_related":CLIP,
        "distinct_dsp1_raw":len(algs),
        "distinct_rel227_raw":len(clip),
        "dsp1_code_frequency":[{"hex":f"{raw:02X}","count":n} for raw,n in algs.most_common()],
        "clipping_code_frequency":[{"hex":f"{raw:02X}","count":n} for raw,n in clip.most_common()],
        "top_raw_pairs":[{"dsp1_hex":f"{a:02X}","rel227_hex":f"{b:02X}","count":n}
                         for (a,b),n in pair.most_common(25)],
        "samples_conditional_on_dsp1_raw":by_dsp,
        "number_distinct_pairs":len(pair),
        "notes":[
            "The rel227 raw code is neither a proven global clipping enum nor a proven single-field value",
            "Under PC2 Manager lowpass rel183=02, controlled rel227 05/06 corresponded to Medium/None, but prior C rel227=01 displayed Medium",
            "Switching DSP1 to NOTCH 04 may automatically reset rel227 05->01; this is a correlated GUI effect, not proof of bit semantics",
            "Natural ON in the controlled A1 test differs from earlier Natural OFF PC2 Manager experiments",
            "Official GM raw distribution does not prove DSP audio effects, PC1X compatibility or ability to write user Programs"
        ]
    }


def main()->None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    programs=[parse_program(m) for m in get_messages(download(GM_URL))]
    result=summarize(collect_layers(programs))
    body=json.dumps(result,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else:
        print(body)


if __name__=="__main__":
    main()
