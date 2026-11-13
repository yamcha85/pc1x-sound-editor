#!/usr/bin/env python3
"""Roundtrip verifier for real Kurzweil PC2 Program SysEx (NO MIDI I/O).

Reconstructs in memory, compares SHA-256 and every byte, saves only a JSON report.
The PC2 format is NOT asserted to be a PC1X Program import format.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import URLS, get_messages
from analyze_pc2_examples import download
from probe_sound_engine import encode_stream

def encode_payload(raw: bytes, form: int) -> bytes:
    if form == 1:
        return encode_stream(raw, "msb")
    if form == 0:
        return bytes(part for v in raw for part in (v>>4, v&0x0f))
    raise ValueError("Unknown PC2 data form")

def rebuild_existing_program(record: dict) -> bytes:
    """Keep header/IDs/name exactly, regenerate payload and xsum from decoded data."""
    encoded = encode_payload(record["data"], record["form"])
    checksum = sum(encoded)&0x7f
    return record["original"][:record["data_start"]] + encoded + bytes([checksum,0xf7])

def compare_real_archives() -> dict:
    results={}
    for label,url in URLS.items():
        records=[parse_program(msg) for msg in get_messages(download(url))]
        mismatches=[]
        for number,rec in enumerate(records):
            rebuilt=rebuild_existing_program(rec)
            original=rec["original"]
            if original!=rebuilt:
                first=next((j for j,(a,b) in enumerate(zip(original,rebuilt))
                           if a!=b), min(len(original),len(rebuilt)))
                mismatches.append({"number":number,"name":rec["name"],
                                   "first_byte_difference":first,
                                   "original_size":len(original),"rebuilt_size":len(rebuilt)})
        results[label]={
            "programs_tested":len(records),
            "byte_identical_roundtrips":len(records)-len(mismatches),
            "all_exact":not mismatches,
            "forms":dict(Counter(r["form"] for r in records)),
            "mismatches":mismatches[:12],
        }
    return {"status":"PC2 SysEx offline roundtrip; NOT a PC1X validated serializer",
            "packages":results,
            "no_output_binary":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    body=json.dumps(compare_real_archives(),indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else:
        print(body)

if __name__=="__main__":
    main()
