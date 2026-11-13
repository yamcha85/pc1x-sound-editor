#!/usr/bin/env python3
"""Characterize selected 232-byte periodic motifs in PC1X firmware (no binary export).

Hypotheses only. This tool does not decode or install a Program.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import zipfile

from analyze_firmware import reconstruct_sysex
from probe_sound_engine import decode_stream
from scan_pc1x_layer_periodicity import contrast

PEAKS=((2,27328),(2,29376),(3,384),(3,25920),(3,25984))
PERIOD=232

def describe_peak(data:bytes,offset:int)->dict:
    sample=data[offset:offset+PERIOD]
    if len(sample)!=PERIOD: raise ValueError("Invalid peak offset")
    frequencies=Counter(sample)
    identical_runs=1
    while offset+(identical_runs+1)*PERIOD<=len(data):
        other=data[offset+identical_runs*PERIOD:offset+(identical_runs+1)*PERIOD]
        if other!=sample: break
        identical_runs+=1
    return {
        "offset":offset,
        "candidate_period_bytes":PERIOD,
        "exactly_identical_full_232byte_consecutive_records":identical_runs,
        "fraction_equal_to_next_full_232":round(sum(
            a==b for a,b in zip(sample,data[offset+PERIOD:offset+2*PERIOD]))/PERIOD,4),
        "unique_byte_values":len(frequencies),
        "zero_fraction":round(frequencies[0]/PERIOD,4),
        "dominant_byte_frequency":round(frequencies.most_common(1)[0][1]/PERIOD,4),
        "shannon_entropy_bits_per_byte":round(-sum(
            p*math.log2(p) for p in (n/PERIOD for n in frequencies.values())),4),
        "fragment_hash_sha256":hashlib.sha256(sample).hexdigest(),
        "contrast_232_vs_231_233":contrast(data,offset),
        "longest_exact_occurrence_count_within_block":data.count(sample),
    }

def analyze(archive:Path)->dict:
    with zipfile.ZipFile(archive) as z:
        mids=[x for x in z.namelist() if x.lower().endswith(".mid")]
        if len(mids)!=1:raise ValueError("Expected one MIDI file")
        messages=[m["data"] for m in reconstruct_sysex(z.read(mids[0]))]
    out=[]
    for index,offset in PEAKS:
        msg=messages[index]
        if len(msg)!=74919:raise ValueError("Unexpected data frame")
        decoded,_,_=decode_stream(msg[19:-1],"msb")
        out.append({"message_index":index,**describe_peak(decoded,offset)})
    return {
        "status":"A matching period alone is not evidence that sound programs have been located",
        "selected_peaks":out,
        "notes":"Metadata only. Byte positions refer to unverified MSB-first candidate decoder."
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    body=json.dumps(analyze(args.archive),indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else: print(body)
if __name__=="__main__":
    main()
