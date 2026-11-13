#!/usr/bin/env python3
"""Profile 16-byte layer windows near known PC2 Pitch/DSP/Amp controls.

Grounded fields (PC2 Manager editor, Solar Lead, Natural OFF):
Pitch Source1 = rel172, DSP1 Frequency Source1 = rel188, Amp Source1 = rel220.
Those anchors are 16 / 32 bytes apart. A possible *intermediate* window
with a Source1-like position at rel204 is a structural HYPOTHESIS ONLY.
None of the bytes profiled here are independently established as an
algorithm selector. PC2's panel manual says factory-associated DSP
functions cannot be replaced by the panel Program Editor (5-2, 4-10).
This script is purely read-only and exports aggregates, not Program dumps.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages

GM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
BASE=290
STRIDE=232
WINDOWS={
    "pitch":(166,181),
    "dsp1_frequency_observed":(182,197),
    "dsp2_hypothetical":(198,213),
    "final_amp":(214,229),
}
SOURCE1_REL={"pitch":172,"dsp1_frequency_observed":188,
             "dsp2_hypothetical":204,"final_amp":220}
KNOWN_SOURCE1={"pitch","dsp1_frequency_observed","final_amp"}
MODULATION_IDS_SAMPLED={0,1,2,3,4,6,13,14,15,16,33,34,35,36,112,114,115,116,121,127}


def collect_layers(programs:list[dict])->list[dict]:
    rows=[]
    for p in programs:
        data=p["data"]
        layers,remaining=divmod(len(data)-BASE,STRIDE)
        if remaining or not (1<=layers<=4):
            continue
        for i in range(layers):
            start=BASE+i*STRIDE
            rows.append({"program":p["name"],"layer_index":i,
                         "bytes":data[start:start+STRIDE]})
    return rows


def shannon(values:Counter)->float:
    n=sum(values.values())
    if n<=0:return 0.
    return round(-sum((c/n)*math.log2(c/n) for c in values.values()),3)


def describe_offset(rows:list[dict],rel:int)->dict:
    hist=Counter(row["bytes"][rel] for row in rows)
    N=len(rows)
    dominant=hist.most_common(1)[0]
    return {
        "relative_offset":rel,
        "candidate_pc1x_first_layer_offset":BASE+rel,
        "distinct_raw_values":len(hist),
        "raw_zero_count":hist[0],
        "dominant_raw_hex":f"{dominant[0]:02X}",
        "dominant_count":dominant[1],
        "dominant_percentage":round(dominant[1]*100/N,2),
        "shannon_entropy_bits":shannon(hist),
        "raw_codes_in_sampled_control_source_set":sum(n for raw,n in hist.items() if raw in MODULATION_IDS_SAMPLED),
        "top_raw_values":[{"hex":f"{v:02X}","count":n} for v,n in hist.most_common(8)],
    }


def summarize(rows:list[dict])->dict:
    if not rows:raise ValueError("No PC2 layer rows")
    window_reports={}
    all_descriptors={}
    for name,(lo,hi) in WINDOWS.items():
        ds=[describe_offset(rows,rel) for rel in range(lo,hi+1)]
        for x in ds:all_descriptors[x["relative_offset"]]=x
        src=SOURCE1_REL[name]
        # These are 6 bytes before the observed Source1-equivalent byte.
        # In the hypothetical DSP2 slot no Source1 identity is assumed.
        pre=[x for x in ds if x["relative_offset"]<src]
        signature_hist=Counter(tuple(r["bytes"][rel] for rel in range(lo,src))
                               for r in rows)
        src_hist=Counter(r["bytes"][src] for r in rows)
        quartet=[src+2,src+3,src+4,src+5]
        window_reports[name]={
            "window_start":lo,"window_end":hi,
            "anchor_source1_relative_candidate":src,
            "source1_known_from_editor":name in KNOWN_SOURCE1,
            "source1_like_position_untested":name not in KNOWN_SOURCE1,
            "pre_source_region_start":lo,"pre_source_region_end":src-1,
            "pre_source_six_byte_unique_signatures":len(signature_hist),
            "pre_source_six_byte_top_signatures":[
                {"byte_hex_sequence":[f"{v:02X}" for v in sig],"count":n}
                for sig,n in signature_hist.most_common(5)
            ],
            "candidate_source1_position_distinct_values":len(src_hist),
            "candidate_source1_position_top_values":[
                {"hex":f"{v:02X}","count":n} for v,n in src_hist.most_common(10)
            ],
            "source2_quartet_relative_if_same_layout":quartet,
            "descriptors":ds,
        }
    # Relative byte offsets are a shortlist for a controlled PC2 editor
    # feasibility check, NOT algorithm IDs. First 6 bytes of each 16-byte
    # neighborhood are singled out because known controls start at +6.
    candidates=[]
    for name,rep in window_reports.items():
        for x in rep["descriptors"]:
            if x["relative_offset"]>=rep["anchor_source1_relative_candidate"]:
                continue
            if not 2<=x["distinct_raw_values"]<=64:
                continue
            if x["dominant_percentage"]>=99:
                continue
            candidates.append({
                "region":name,
                "relative_offset":x["relative_offset"],
                "candidate_pc1x_first_layer_offset":x["candidate_pc1x_first_layer_offset"],
                "distinct":x["distinct_raw_values"],
                "entropy_bits":x["shannon_entropy_bits"],
                "dominant_percentage":x["dominant_percentage"],
                "interpretation":"unlabeled byte preceding source fields; NOT identified as DSP algorithm selector",
            })
    candidates.sort(key=lambda x:(-x["entropy_bits"],x["relative_offset"]))
    # Find representative GM programs covering different unknown +1-byte codes
    # for the first two DSP-like records. These names are prompts to inspect
    # PC2 Manager's DSP labels, not assertions about algorithm IDs.
    pair_counts=Counter((r["bytes"][183],r["bytes"][199]) for r in rows)
    pair_examples={}
    for r in rows:
        pair=(r["bytes"][183],r["bytes"][199])
        pair_examples.setdefault(pair,{"program":r["program"],"layer_number":r["layer_index"]+1})
    ordered=sorted(pair_counts,key=lambda p:(-pair_counts[p],p))
    selected=[];seen_183=set();seen_199=set()
    for pair in ordered:
        if pair[0] not in seen_183 or pair[1] not in seen_199:
            selected.append(pair);seen_183.add(pair[0]);seen_199.add(pair[1])
        if len(selected)>=15:break
    for pair in ordered:
        if len(selected)>=15:break
        if pair not in selected:selected.append(pair)
    representatives=[
        {
            "program":pair_examples[p]["program"],
            "layer_number":pair_examples[p]["layer_number"],
            "relative_182_tag_hex":"50",
            "relative_183_code_hex":f"{p[0]:02X}",
            "relative_198_tag_hex":"51",
            "relative_199_code_hex":f"{p[1]:02X}",
            "relative_214_tag_hex":"52",
            "relative_215_code_hex":"01",
            "layers_with_same_pair":pair_counts[p],
            "what_to_collect":"PC2 Manager displayed DSP function names for this exact program and layer"
        } for p in selected
    ]
    tag_triplet_consistent=all(
        (r["bytes"][182],r["bytes"][198],r["bytes"][214])==(0x50,0x51,0x52) for r in rows
    )
    return {
        "evidence_tier":"STAT_PC2 only, no algorithm byte identities verified",
        "source":"Official Kurzweil PC2 GM Program SysEx (128 expected)",
        "candidate_layer_records":len(rows),
        "known_editor_anchors":{"pitch_source1":172,"dsp1_filter_frequency_source1":188,
                                "final_amp_source1":220},
        "hypothesis":"16-byte recurring windows; 204 is a potential aligned field in an unverified DSP2 region",
        "repeated_record_markers":{
            "offsets":[182,198,214],
            "raw_hex":["50","51","52"],
            "all_layers_match":tag_triplet_consistent,
            "adjacent_unknown_codes":[183,199],
            "distinct_codes_183":len({r["bytes"][183] for r in rows}),
            "distinct_codes_199":len({r["bytes"][199] for r in rows}),
            "constant_following_215_raw_hex":"01",
            "status":"structural pattern only; names and roles of codes not proven"
        },
        "candidate_program_layer_examples_for_supervised_dsp_name_match":representatives,
        "windows":window_reports,
        "unlabeled_pre_source_offsets_to_ask_editor_agent_about":candidates[:30],
        "critical_manual_finding":{
            "source":"Kurzweil PC2 Musician's Guide (printed pages 4-10 and 5-2)",
            "url":"https://kurzweil.com/wp-content/uploads/2019/10/pc2kbd.pdf",
            "fact":"Front panel Program Editor can change parameters of factory-assigned DSP functions, not choose different DSP functions",
            "scope":"PC2 front-panel editor; whether PC2 Manager third-party can change functions or load alternate Program structures is unverified"
        },
        "important_limits":[
            "The 16-byte periodicity of observed modulation anchors does not demonstrate a mutable algorithm ID",
            "Byte 204 is NOT known to be DSP2 Source1; it is only a position compatible with periodic layout",
            "Statistical variability cannot distinguish algorithm selector from coarse parameters, controllers, padding or flags",
            "No PC1X OS 1.01 device edits for these unknown offsets, no audio proof, OS 2.02 not established",
            "The Sound ROM may encode factory-selected DSP function identities or restrict editing independently of the Program",
        ],
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    programs=[parse_program(msg) for msg in get_messages(download(GM_URL))]
    report=summarize(collect_layers(programs))
    payload=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(payload,encoding="utf-8")
    else:print(payload)


if __name__=="__main__":
    main()
