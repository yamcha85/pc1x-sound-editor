#!/usr/bin/env python3
"""Analyze official PC2 sound/program SysEx examples as *comparative* evidence.

PC2 files are NOT PC1X firmware or confirmed-compatible PC1X Programs. Do not
transmit these files to a PC1X. The analysis outputs only metadata.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import statistics
import urllib.request
import zipfile
from analyze_firmware import reconstruct_sysex
from diff_program_sysex import parse_raw_syx

URLS = {
    "PC2 GM RAM": "https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip",
    "PC2 electric piano": "https://kurzweil.com/wp-content/uploads/2019/10/PC2Ep.zip",
}


def cluster_sizes(sizes: list[int], max_gap: int = 40) -> list[dict]:
    """Purely descriptive clusters of SysEx wire lengths; not layer counts."""
    if not sizes:
        return []
    groups = [[min(sizes)]]
    for size in sorted(sizes)[1:]:
        if size - groups[-1][-1] > max_gap:
            groups.append([size])
        else:
            groups[-1].append(size)
    return [
        {"min": min(group), "max": max(group), "count": len(group),
         "median": statistics.median(group)}
        for group in groups
    ]


def stable_header_bytes(messages: list[bytes], length: int = 20) -> list[dict]:
    """Values constant at specific offsets, for describing object framing."""
    if not messages:
        return []
    size = min(length, *(len(m) for m in messages))
    return [
        {"offset": i, "hex": f"{messages[0][i]:02x}"}
        for i in range(size)
        if all(m[i] == messages[0][i] for m in messages)
    ]

def summarize_messages(messages: list[bytes]) -> dict:
    sizes=[len(x) for x in messages]
    prefix = Counter(m[1:9].hex(" ") for m in messages)
    return {
        "messages":len(messages),
        "sizes":{"min":min(sizes) if sizes else None,
                 "median":statistics.median(sizes) if sizes else None,
                 "max":max(sizes) if sizes else None},
        "common_sizes":Counter(sizes).most_common(12),
        "size_clusters":cluster_sizes(sizes),
        "constant_header_offsets":stable_header_bytes(messages),
        "prefix_8_bytes_counts":prefix.most_common(12),
        "all_midi_safe":all(m[0]==0xf0 and m[-1]==0xf7 and
                            all(v<0x80 for v in m[1:-1]) for m in messages),
        "first_four_message_sha256":[hashlib.sha256(m).hexdigest() for m in messages[:4]],
    }

def inspect_zip(raw: bytes) -> dict:
    out={"archive_sha256":hashlib.sha256(raw).hexdigest(),
         "members":[]}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for name in z.namelist():
            info=z.getinfo(name)
            entry={"name":name,"bytes":info.file_size}
            if name.lower().endswith((".mid",".midi",".syx")):
                content=z.read(info)
                if content.startswith(b"MThd"):
                    messages=[seg["data"] for seg in reconstruct_sysex(content)]
                elif content.startswith(b"\xf0"):
                    messages=parse_raw_syx(content)
                else:
                    entry["error"]="Not a standard MIDI or SysEx payload"
                    messages=[]
                entry["sys_ex_analysis"]=summarize_messages(messages)
            out["members"].append(entry)
    return out

def download(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url,headers={
            "User-Agent":"pc1x-research/0.1 (static comparative format analysis)"}),timeout=35) as res:
        data=res.read(20*1024*1024 + 1)
    if len(data)>20*1024*1024 or not zipfile.is_zipfile(io.BytesIO(data)):
        raise ValueError("Not a valid bounded ZIP download")
    return data

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    report={"purpose":"PC2 comparison only; no PC1X compatibility proven",
            "sources":{}}
    for name,url in URLS.items():
        try:
            report["sources"][name]={"url":url, **inspect_zip(download(url))}
        except Exception as exc:
            report["sources"][name]={"url":url,"error":str(exc)}
    result=json.dumps(report,indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(result,encoding="utf-8")
    else:print(result)

if __name__=="__main__":
    main()
