#!/usr/bin/env python3
"""Read-only search for shared *binary fingerprints* between PC2 Program objects
and candidate decoded PC1X firmware/preset data.

This is comparative evidence only. A no-hit result cannot disprove common sound
definitions: data could differ by version, compression, packing or IDs.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import zipfile

from analyze_firmware import reconstruct_sysex
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from analyze_pc2_examples import download
from probe_sound_engine import decode_stream
from triage_firmware import unpack_seven_bit

GMRAM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
PC2EP_URL="https://kurzweil.com/wp-content/uploads/2019/10/PC2Ep.zip"


def sample_fingerprints(raw: bytes, size: int = 24) -> list[tuple[int,bytes]]:
    positions=(0,8,16,24,32,64,96,128,160,192,224,256,280,290,
               306,322,354,386,418,450,482,514,522,554,602,650,
               698,754,802,850,898,986,1050)
    samples=[]
    for offset in positions:
        candidate=raw[offset:offset+size]
        if len(candidate)!=size:
            continue
        # Reject zero padding and low-complexity patterns.
        if len(set(candidate))<10 or sum(b!=0 for b in candidate)<16:
            continue
        samples.append((offset,candidate))
    return samples


def search_candidates(needles: list[dict], haystacks: dict[str, bytes]) -> list[dict]:
    hits=[]
    for fragment in needles:
        for variant,full in haystacks.items():
            off=full.find(fragment["data"])
            if off>=0:
                hits.append({"source":fragment["source"],
                             "program":fragment["program"],
                             "source_offset":fragment["offset"],
                             "source_fingerprint_sha256":hashlib.sha256(fragment["data"]).hexdigest(),
                             "firmware_codec":variant,
                             "firmware_offset":off,
                             "fingerprint_length":len(fragment["data"])})
    return hits


def inspect_pc1x(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as archive:
        midi=[n for n in archive.namelist() if n.lower().endswith(".mid")]
        if len(midi)!=1:
            raise ValueError("Expected one firmware MIDI")
        messages=reconstruct_sysex(archive.read(midi[0]))
    unique=[]
    seen=set()
    for msg in messages:
        data=msg["data"]
        if len(data)!=74919:
            continue
        sha=hashlib.sha256(data).hexdigest()
        if sha in seen:
            continue
        seen.add(sha)
        unique.append(data)
    if len(unique)!=31:
        raise ValueError("Unexpected number of distinct firmware blocks")
    packed=[m[19:-1] for m in unique]
    decoded = {}
    for direction in ("msb","lsb"):
        decoded["7bitstream_"+direction] = b"".join(decode_stream(p,direction)[0] for p in packed)
    for place in ("first","last"):
        for order in ("lsb","msb"):
            decoded[f"mask_{place}_{order}"]=b"".join(
                unpack_seven_bit(p,place,order) for p in packed)
    return decoded


def analyze(archive: Path) -> dict:
    banks={}
    for name,url in (("GMRAM",GMRAM_URL),("PC2Ep",PC2EP_URL)):
        bank=[parse_program(m) for m in get_messages(download(url))]
        banks[name]=bank
    source=[]
    for label,bank in banks.items():
        for obj in bank[:32] if label=="GMRAM" else bank[:5]:
            for offset,data in sample_fingerprints(obj["data"]):
                source.append({"source":label,"program":obj["name"],
                               "offset":offset,"data":data})
    decoded=inspect_pc1x(archive)
    matches=search_candidates(source,decoded)
    return {
        "status":"COMPARATIVE, not PC1X Program parser or serializer",
        "tested_pc2_objects":{k:min(len(v),32 if k=="GMRAM" else 5) for k,v in banks.items()},
        "fingerprints_tested":len(source),
        "fingerprint_bytes":24,
        "firmware_representations":{k:len(v) for k,v in decoded.items()},
        "exact_high_complexity_hits":matches[:60],
        "total_exact_hits":len(matches),
        "limitations":[
            "No match does not show no preset objects: the PC2 GM bank may differ from factory PC1X presets.",
            "Even a match does not prove the PC1X accepts PC2 SysEx user objects.",
            "No firmware or complete Program data are exported."
        ]
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    body=json.dumps(analyze(args.archive),indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else:print(body)


if __name__=="__main__":
    main()
