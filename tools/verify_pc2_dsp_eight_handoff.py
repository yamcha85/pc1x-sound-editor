#!/usr/bin/env python3
"""Independently verify 8 PC2 GM DSP windows and complete Program hashes.

Input is a PC1X Next *preliminary* raw-byte report. Verify against official
Kurzweil PC2 GMRAM Program SysEx; never infer function labels or change data.
Exports only short windows, hashes, counts and verification status.
"""
from __future__ import annotations

import argparse
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path

from analyze_pc2_examples import download
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages

GM_URL="https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip"
EVIDENCE=Path(__file__).resolve().parents[1]/"evidence"/"pc2-dsp-eight-window-handoff-2026-11-13.json"
LAYER_BASE=290
LAYER_STRIDE=232
WINDOW_BEGIN=182
WINDOW_END_EXCLUSIVE=216


def sha256(value:bytes)->str:
    return hashlib.sha256(value).hexdigest()


def validate_reference(reference:dict, strict_count:bool=True)->None:
    entries=reference["entries"]
    if strict_count and len(entries)!=8:
        raise ValueError("Expected exactly eight Program/layer observations")
    seen=set()
    for entry in entries:
        key=(entry["program"],entry["layer"])
        if key in seen:
            raise ValueError(f"Duplicate Program/layer {key}")
        seen.add(key)
        span=bytes.fromhex(entry["byte_window_hex"])
        if len(span)!=34:
            raise ValueError(f"Expected 34 bytes for {key}, got {len(span)}")
        if [span[0],span[16],span[32],span[33]]!=[0x50,0x51,0x52,0x01]:
            raise ValueError(f"Missing 50/51/52/01 markers in {key}")
        if f"{span[1]:02X}" != entry["byte183_hex"]:
            raise ValueError(f"Wrong byte183 for {key}")
        if f"{span[17]:02X}" != entry["byte199_hex"]:
            raise ValueError(f"Wrong byte199 for {key}")
        for k in ("frame_sha256","decoded_program_body_sha256"):
            if len(entry[k])!=64 or any(v not in "0123456789abcdef" for v in entry[k]):
                raise ValueError(f"Not a hex SHA256: {key} {k}")
    byname=defaultdict(list)
    for item in entries:
        byname[item["program"]].append(item)
    for name,group in byname.items():
        if len(group)>1:
            if len({x["frame_sha256"] for x in group})!=1 or len({x["decoded_program_body_sha256"] for x in group})!=1:
                raise ValueError("Different whole-Program hashes for different layers of the same Program")


def verify_programs(programs:list[dict],reference:dict,zip_sha:str|None=None,strict_handoff:bool=True,fail_on_mismatch:bool=True)->dict:
    validate_reference(reference,strict_count=strict_handoff)
    byname=defaultdict(list)
    for p in programs:
        byname[p["name"]].append(p)
    results=[]
    for row in reference["entries"]:
        name=row["program"]
        expected_frame=row["frame_sha256"]
        expected_body=row["decoded_program_body_sha256"]
        matches=[p for p in byname.get(name,[])
                 if sha256(p["original"])==expected_frame and sha256(p["data"])==expected_body]
        if len(matches)!=1:
            alternatives=[{
                "program_id_field":candidate["program_id_field"],
                "frame_sha256":sha256(candidate["original"]),
                "decoded_program_body_sha256":sha256(candidate["data"]),
                "frame_sha256_matches_report":sha256(candidate["original"])==expected_frame,
                "body_sha256_matches_report":sha256(candidate["data"])==expected_body,
                "reported_layer_exists":len(candidate["data"])>=LAYER_BASE+row["layer"]*LAYER_STRIDE,
                "reported_layer_34_bytes_match":(
                    candidate["data"][LAYER_BASE+(row["layer"]-1)*LAYER_STRIDE+WINDOW_BEGIN:
                                      LAYER_BASE+(row["layer"]-1)*LAYER_STRIDE+WINDOW_END_EXCLUSIVE]
                    ==bytes.fromhex(row["byte_window_hex"])
                    if len(candidate["data"])>=LAYER_BASE+row["layer"]*LAYER_STRIDE else False
                )
            } for candidate in byname.get(name,[])]
            issue={
                "name":name,"layer":row["layer"],
                "status":"unverified",
                "reason":f"expected exactly one Program matching both hashes, got {len(matches)}",
                "reported_frame_sha256":expected_frame,
                "reported_body_sha256":expected_body,
                "same_name_candidates_in_official_bank":alternatives,
            }
            if fail_on_mismatch:
                raise AssertionError(f"{name}, layer {row['layer']}: {issue['reason']} ; candidate diagnostics: {alternatives}")
            results.append(issue)
            continue
        p=matches[0]
        count,remainder=divmod(len(p["data"])-LAYER_BASE,LAYER_STRIDE)
        if remainder or not (1<=count<=4):
            raise AssertionError(f"{name}: invalid layer model")
        layer=row["layer"]
        if not 1<=layer<=count:
            raise AssertionError(f"{name}: layer {layer} not present")
        at=LAYER_BASE+(layer-1)*LAYER_STRIDE+WINDOW_BEGIN
        segment=p["data"][at:at+34]
        expected=bytes.fromhex(row["byte_window_hex"])
        if segment!=expected:
            indices=[WINDOW_BEGIN+i for i,(a,b) in enumerate(zip(segment,expected)) if a!=b]
            if fail_on_mismatch:
                raise AssertionError(f"{name}, layer {layer}: decoded DSP span mismatch at relative offsets {indices}")
            results.append({
                "name":name,"layer":layer,
                "status":"unverified","reason":"decoded 34-byte DSP window mismatch",
                "different_relative_offsets":indices,
                "official_byte_window_hex":segment.hex(" ").upper(),
                "reported_byte_window_hex":expected.hex(" ").upper()
            })
            continue
        results.append({
            "name":name,"layer":layer,
            "status":"verified",
            "program_id_field":p["program_id_field"],
            "decoded_program_body_bytes":len(p["data"]),
            "program_layer_count":count,
            "frame_sha256_verified":True,
            "decoded_body_sha256_verified":True,
            "all_34_relative_window_bytes_verified":True,
            "relative_183_hex":f"{segment[1]:02X}",
            "relative_199_hex":f"{segment[17]:02X}",
            "reported_frame_sha256":expected_frame,
            "reported_body_sha256":expected_body
        })
    reported_zip=reference["source"]["zip_sha256_reported"]
    return {
        "verification_status":(
            "all eight independently verified" if all(x["status"]=="verified" for x in results)
            else "partial: some independently verified and some discrepancies requiring collaborator follow-up"
        ),
        "evidence_level":"STAT_PC2: integrity/structural verification, NOT DSP algorithm identity",
        "official_zip_sha256":zip_sha,
        "collaborator_local_zip_sha256":reported_zip,
        "zip_sha256_same_as_collaborator":None if zip_sha is None else (zip_sha==reported_zip),
        "program_messages_in_bank":len(programs),
        "program_objects_verified":len({x["name"] for x in results if x["status"]=="verified"}),
        "program_objects_in_requested_eight":len({x["name"] for x in results}),
        "layer_windows_verified":sum(x["status"]=="verified" for x in results),
        "layer_windows_unverified":sum(x["status"]!="verified" for x in results),
        "unique_183_codes_in_verified":len({x["relative_183_hex"] for x in results if x["status"]=="verified"}),
        "unique_199_codes_in_verified":len({x["relative_199_hex"] for x in results if x["status"]=="verified"}),
        "outcomes":results,
        "not_verified":[
            "PC2 Manager DSP labels and editability: no screenshots/UI inspection in reported handoff",
            "No causal association of raw 183/199 with DSP function or algorithm",
            "No PC1X device tests or format compatibility for OS1.01/2.02"
        ],
    }


def main()->None:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    reference=json.loads(EVIDENCE.read_text(encoding="utf-8"))
    archive=download(GM_URL)
    objects=[parse_program(message) for message in get_messages(archive)]
    report=verify_programs(objects,reference,sha256(archive),fail_on_mismatch=False)
    txt=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(txt,encoding="utf-8")
    else:
        print(txt)


if __name__=="__main__":
    main()
