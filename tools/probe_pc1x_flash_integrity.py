#!/usr/bin/env python3
"""Investigate PC1X OS update frame integrity without attempting to write a device.

Probes potential header-integrity fields and non-zero padding bits. These are
diagnostics: do not treat a candidate match as a proven boot-block protocol.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import zipfile
from analyze_firmware import reconstruct_sysex
from probe_sound_engine import decode_stream,encode_stream

def integrity_observations(frames: list[bytes]) -> dict:
    unique={}
    for msg in frames:
        if msg[:7]!=b"\xf0\x07\x00\x30\x01\x04\x02" or len(msg)!=74919 or msg[-1]!=0xf7:
            raise ValueError("Unexpected FlashROM data frame")
        unique.setdefault(hashlib.sha256(msg).hexdigest(),msg)
    messages=list(unique.values())
    candidate_checks={
        "sum_packed":lambda m:sum(m[19:-1])&127,
        "neg_sum_packed":lambda m:(-sum(m[19:-1]))&127,
        "xor_packed":lambda m:__import__("functools").reduce(
            lambda x,y:x^y,m[19:-1],0)&127,
        "sum_header_7_to_18":lambda m:sum(m[7:19])&127,
    }
    matching={}
    for rule,fn in candidate_checks.items():
        values=[fn(msg) for msg in messages]
        matches=[]
        for offset in range(7,19):
            yes=sum(msg[offset]==value for msg,value in zip(messages,values))
            matches.append({"header_offset":offset,"matches":yes,"out_of":len(messages)})
        matching[rule]=sorted(matches,key=lambda row:-row["matches"])[:5]
    pad=[]
    last=[]
    for idx,msg in enumerate(messages,1):
        data=msg[19:-1]
        decoded,remaining,padding=decode_stream(data,"msb")
        repacked=encode_stream(decoded,"msb")
        wrong=[i for i,(a,b) in enumerate(zip(data,repacked)) if a!=b]
        pad.append(padding)
        last.append({"unique_frame_index":idx,
                     "last_data_byte_hex":f"{data[-1]:02x}",
                     "nonzero_padding_5bit_value":padding,
                     "bits_remaining":remaining,
                     "repack_mismatch_count":len(wrong),
                     "repack_mismatch_only_last":wrong==[len(data)-1],
                     "encoded_byte_sum_mod128":sum(data)&127,
                     "checksum_candidate_last_byte":data[-1],
                     "last_byte_diff_mask":data[-1]^repacked[-1],
                     })
    return {
        "status":"Static boot-block diagnostics, no verified PC1X checksum",
        "unique_frames":len(messages),
        "decoded_candidate_bytes_per_frame":65536,
        "padding_bit_counts":dict(Counter(pad)),
        "padding_is_restricted_to_zero_or_16":all(x in (0,16) for x in pad),
        "repack_only_differs_in_last_packed_byte":all(x["repack_mismatch_count"]<=1
            and (x["repack_mismatch_count"]==0 or x["repack_mismatch_only_last"])
            for x in last),
        "candidate_integrity_correlations":matching,
        "last_bytes":last,
        "interpretation_warning":"The firmware update protocol is NOT the PC2 Program object SysEx format. Do not assume PC2 xsum applies."
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    with zipfile.ZipFile(args.archive) as z:
        names=[x for x in z.namelist() if x.lower().endswith(".mid")]
        if len(names)!=1:
            raise ValueError("Expected one firmware MIDI")
        messages=[s["data"] for s in reconstruct_sysex(z.read(names[0]))]
    report=integrity_observations(messages[1:-1])
    text=json.dumps(report,indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(text,encoding="utf-8")
    else:print(text)
if __name__=="__main__":
    main()
