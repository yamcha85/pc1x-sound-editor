#!/usr/bin/env python3
"""Look for PC2-like 232-byte periodic structures in candidate PC1X Flash data.

Heuristic only: a positive signal is not proof of a Program object, and a
negative result cannot rule out packed/compressed or different-format PC1X data.
No binary content leaves analysis environment; only score summaries.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import statistics
import zipfile

from analyze_firmware import reconstruct_sysex
from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from probe_sound_engine import decode_stream

PC2_GMRAM = "https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
RECORD_BYTES = 232

def pair_similarity(data:bytes,start:int,stride:int,width:int=232)->float:
    if start<0 or start+stride+width>len(data):
        raise ValueError("Insufficient data for pair")
    a=memoryview(data)[start:start+width]
    b=memoryview(data)[start+stride:start+stride+width]
    return sum(x==y for x,y in zip(a,b))/width

def contrast(data:bytes,start:int,width:int=208)->dict:
    controls=(224,230,231,233,234,240,256)
    scores={stride:pair_similarity(data,start,stride,width) for stride in (*controls,232)}
    best_control=max(scores[x] for x in controls)
    return {
        "same_byte_fraction_at_232":round(scores[232],4),
        "neighbor_strides_mean":round((scores[231]+scores[233])/2,4),
        "delta_over_231_233":round(scores[232]-(scores[231]+scores[233])/2,4),
        "best_competing_stride":max(controls,key=lambda x:scores[x]),
        "best_competing_similarity":round(best_control,4),
        "delta_over_best_control":round(scores[232]-best_control,4),
    }

def motif_quality(block: bytes) -> dict:
    """Report how much information a candidate 232-byte record contains."""
    if not block:
        raise ValueError("Empty record")
    counts=Counter(block)
    probs=[count/len(block) for count in counts.values()]
    return {
        "distinct_bytes":len(counts),
        "entropy_bits_per_byte":round(-sum(p*math.log2(p) for p in probs),3),
        "dominant_byte_fraction":round(max(probs),4),
    }

def diverse_enough(q:dict)->bool:
    """Exclude trivial alternating patterns and long almost-constant padding."""
    return (q["distinct_bytes"]>=12 and
            q["entropy_bits_per_byte"]>=2.5 and
            q["dominant_byte_fraction"]<=0.60)


def calibrate()->dict:
    program_objects=[parse_program(m) for m in get_messages(download(PC2_GMRAM))]
    observations=[]
    qualities=[]
    for item in program_objects:
        n=(item["size"]-290)//232
        if item["size"]!=290+n*232 or n<2: continue
        for i in range(n-1):
            observations.append(contrast(item["data"],290+i*232))
            qualities.append(motif_quality(item["data"][290+i*232:290+(i+1)*232]))
    deltas=[r["delta_over_231_233"] for r in observations]
    strengths=[r["same_byte_fraction_at_232"] for r in observations]
    return {"programs":len(program_objects),
            "adjacent_candidate_layer_pairs":len(observations),
            "median_232_stride_similarity_over_228_bytes":round(statistics.median(strengths),4),
            "median_delta_vs_neighbor_strides":round(statistics.median(deltas),4),
            "maximum_delta":round(max(deltas),4),
            "fraction_with_delta_gt_0_10":round(sum(d>0.10 for d in deltas)/len(deltas),4),
            "median_delta_vs_best_control":round(statistics.median(
                r["delta_over_best_control"] for r in observations),4),
            "median_distinct_bytes_in_candidate_layer":statistics.median(q["distinct_bytes"] for q in qualities),
            "median_entropy_bits":statistics.median(q["entropy_bits_per_byte"] for q in qualities),
            "fraction_passing_motif_diversity":round(sum(diverse_enough(q) for q in qualities)/len(qualities),4),
            "warning":"Calibration assumes candidate layer area begins at 290, not fully proven."}

def scan_pc1x(path:Path, step:int=32, top:int=20)->dict:
    with zipfile.ZipFile(path) as z:
        names=[n for n in z.namelist() if n.lower().endswith(".mid")]
        messages=[m["data"] for m in reconstruct_sysex(z.read(names[0]))]
    seen=set()
    candidates=[]
    samples=0
    low_information_skipped=0
    for i,msg in enumerate(messages):
        if len(msg)!=74919: continue
        digest=__import__("hashlib").sha256(msg).hexdigest()
        if digest in seen: continue
        seen.add(digest)
        raw,_,_=decode_stream(msg[19:-1],"msb")
        # Avoid scanning across 64-KiB frame boundaries until layout is proven.
        for offset in range(0,len(raw)-2*RECORD_BYTES,step):
            samples+=1
            quality=motif_quality(raw[offset:offset+RECORD_BYTES])
            if not diverse_enough(quality):
                low_information_skipped+=1
                continue
            strength=contrast(raw,offset)
            if strength["delta_over_best_control"]>0.10 and strength["same_byte_fraction_at_232"]>0.30:
                candidates.append({"firmware_message_index":i,
                                   "decoded_offset":offset,
                                   **strength,**quality})
    candidates.sort(key=lambda x:(-x["delta_over_best_control"],-x["same_byte_fraction_at_232"]))
    return {
        "unique_frames":len(seen),
        "sample_step_bytes":step,
        "positions_examined":samples,
        "low_information_positions_rejected":low_information_skipped,
        "positions_after_diversity_filter":samples-low_information_skipped,
        "high_contrast_232_positions_after_filter":len(candidates),
        "comparison_strides":[224,230,231,233,234,240,256],
        "top_candidates":candidates[:top],
        "warning":"Even high-entropy 232-byte peaks can arise from lookup tables or unrelated byte structures; verify actual Program objects independently."
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--step",type=int,default=32)
    args=p.parse_args()
    if args.step<4: p.error("Use step >= 4")
    report={"status":"Heuristic similarity scan, not object decoding",
            "pc2_calibration":calibrate(),
            "pc1x_candidate_msb":scan_pc1x(args.archive,step=args.step)}
    body=json.dumps(report,indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else: print(body)

if __name__=="__main__":
    main()
