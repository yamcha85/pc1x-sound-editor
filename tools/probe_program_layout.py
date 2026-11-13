#!/usr/bin/env python3
"""Offline PC2 object layout correlations and PC1X preset-name fingerprint search.

All reports contain only metadata/short names; no proprietary firmware,
no MIDI transmission, and no claims of cross-model compatibility.
"""
from __future__ import annotations
from collections import defaultdict
import argparse
import io
import math
import statistics
import json
from pathlib import Path
import urllib.request
import zipfile
from analyze_firmware import reconstruct_sysex
from analyze_pc2_examples import cluster_sizes, download
from probe_sound_engine import decode_stream
from triage_firmware import unpack_seven_bit

PC2_GMRAM_URL = "https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
CANDIDATE_NAMES = (
    "Subdivide", "Rezzy", "Elan Lead", "Sun Spot", "Analogica",
    "Solar Lead", "Circus Keys", "Reverse Feedback",
    "Grand Piano", "Rotary", "Strings", "KB3"
)

def investigate_header_variants(messages: list[bytes], maximum: int = 90) -> dict:
    """Look for low-cardinality fields correlated to message-length groups."""
    sizes = [len(m) for m in messages]
    clusters = cluster_sizes(sizes)
    if not clusters:
        return {"size_clusters": [], "candidate_positions": []}
    members = [[] for _ in clusters]
    for m in messages:
        group = next(i for i,c in enumerate(clusters) if c["min"] <= len(m) <= c["max"])
        members[group].append(m)
    positions=[]
    for offset in range(min(maximum, min(sizes))):
        distinct_sets = [sorted(set(m[offset] for m in group)) for group in members]
        if (len(distinct_sets)>1 and
                all(len(values)==1 for values in distinct_sets) and
                len({v[0] for v in distinct_sets})==len(distinct_sets)):
            positions.append({"offset":offset, "per_size_group_hex":
                             [f"{values[0]:02x}" for values in distinct_sets]})
    medians=[c["median"] for c in clusters]
    field_values=[]
    overheads=[]
    for group in members:
        raw_field=[(m[10]<<7) | m[11] for m in group if len(m)>11]
        field_values.append(sorted(set(raw_field)))
        overheads.append([len(m)-math.ceil(((m[10]<<7)|m[11])*8/7)
                          for m in group if len(m)>11])
    return {
        "size_clusters":clusters,
        "successive_median_differences":[round(medians[i+1]-medians[i],2)
                                         for i in range(len(medians)-1)],
        "candidate_positions":positions,
        "field_10_11_base128_values":field_values,
        "field_10_11_differences": [
            field_values[i+1][0]-field_values[i][0]
            for i in range(len(field_values)-1)
            if len(field_values[i])==1 and len(field_values[i+1])==1
        ],
        "wire_minus_ceil_field_times_8_over_7": [
            {"min":min(group), "median":statistics.median(group),"max":max(group)}
            if group else None for group in overheads
        ],
        "warning":"Length clusters may reflect layer counts but this has not been proven."
    }

def decode_candidates(payload: bytes) -> dict[str,bytes]:
    versions = {}
    for direction in ("msb","lsb"):
        versions["bitstream_"+direction] = decode_stream(payload,direction)[0]
    for side in ("first","last"):
        for order in ("lsb","msb"):
            versions[f"mask_{side}_{order}"] = unpack_seven_bit(payload,side,order)
    return versions

def find_terms(buf: bytes, words: tuple[str,...]) -> list[dict]:
    hits=[]
    low=buf.lower()
    for term in words:
        target=term.lower().encode("ascii")
        offset=low.find(target)
        if offset>=0:
            hits.append({"term":term,"byte_offset":offset})
    return hits

def search_pc1x_names(path: Path) -> dict:
    with zipfile.ZipFile(path) as z:
        names=[name for name in z.namelist() if name.lower().endswith(".mid")]
        if len(names)!=1:
            raise ValueError("Expected one MIDI update file")
        messages=reconstruct_sysex(z.read(names[0]))
    findings=[]
    compared_frames=set()
    for idx,m in enumerate(messages):
        data=m["data"]
        if len(data)!=74919:
            continue
        sha=__import__("hashlib").sha256(data).hexdigest()
        if sha in compared_frames:
            continue
        compared_frames.add(sha)
        packed=data[19:-1]
        for mode,decoded in ({"raw_sys_ex":data,
                              **decode_candidates(packed)}).items():
            hits=find_terms(decoded,CANDIDATE_NAMES)
            if hits:
                findings.append({"logical_sys_ex_index":idx,"decoder":mode,"matches":hits})
    return {"unique_frames_examined":len(compared_frames),
            "candidate_names":len(CANDIDATE_NAMES),
            "matches":findings,
            "limitation":"No text match does not disprove presence of factory presets. Names may be encoded, compressed, encrypted, or stored elsewhere."}


def read_pc2_objects() -> list[bytes]:
    raw=download(PC2_GMRAM_URL)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        mids=[n for n in archive.namelist() if n.lower().endswith(".mid")]
        if len(mids)!=1:
            raise ValueError("Unexpected PC2 GM archive")
        return [m["data"] for m in reconstruct_sysex(archive.read(mids[0]))]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pc1x_archive",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    report={
        "purpose":"No-device discovery of reusable Program object layout hypotheses",
        "pc2_gm_program_layout":investigate_header_variants(read_pc2_objects()),
        "pc1x_preset_name_search":search_pc1x_names(args.pc1x_archive)
    }
    out=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(out,encoding="utf-8")
    else:
        print(out)

if __name__=="__main__":
    main()
