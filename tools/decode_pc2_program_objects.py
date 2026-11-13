#!/usr/bin/env python3
"""Read-only decoder for Kurzweil PC2 Program SysEx from official example banks.

Experimental PC2 wire format. Not established as compatible with PC1X.
No SysEx transmission, binary modification or re-encoding for installation.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import statistics

from inspect_pc2_program_wire import get_messages, URLS
from analyze_pc2_examples import download
from probe_sound_engine import decode_stream, encode_stream

LAYER_LENGTH = 232
COMMON_LENGTH = 290


def parse_program(msg: bytes) -> dict:
    if len(msg) < 19 or not msg.startswith(b"\xf0\x07\x00\x78\x09\x01\x0a") or msg[-1] != 0xf7:
        raise ValueError("Unrecognized PC2 Program SysEx framing")
    declared = (msg[10] << 7) | msg[11]
    if msg[12] != 0:
        raise ValueError("Unexpected byte immediately before name")
    nul = msg.find(b"\x00", 13, 60)
    if nul == -1:
        raise ValueError("No name terminator found")
    name_raw = msg[13:nul]
    if not name_raw or any(ch < 32 or ch >= 127 for ch in name_raw):
        raise ValueError("Invalid PC2 program name")
    form = msg[nul+1]
    data_start = nul + 2
    if form == 1:
        wire_size = (declared*8+6)//7
        packed = msg[data_start:data_start+wire_size]
        raw, unused_bits, unused_value = decode_stream(packed, "msb")
        # Only the last MIDI byte can contain nonzero unused bits.
        repacked = encode_stream(raw, "msb")
        same_except_pad = (packed[:-1] == repacked[:-1])
    elif form == 0:
        wire_size = declared*2
        packed = msg[data_start:data_start+wire_size]
        if any(b > 15 for b in packed):
            raise ValueError("Non-nibble value in form=0")
        raw = bytes((packed[i]<<4) | packed[i+1] for i in range(0,len(packed),2))
        unused_bits, unused_value = 0, 0
        same_except_pad = True
    else:
        raise ValueError(f"Unknown encoding form={form}")

    if data_start + wire_size != len(msg)-2:
        raise ValueError("Encoded data does not meet checksum/F7 boundary")
    if len(raw) != declared:
        raise ValueError("Decoded length does not match declared length")
    return {
        "name":name_raw.decode("ascii"),
        "program_id_field":(msg[7]<<7)|msg[8],
        "size":declared, "form":form, "data_start":data_start,
        "data":raw, "checksum_byte":msg[-2],
        "reencode_same_except_padding":same_except_pad,
        "unused_padding_bits":unused_bits, "unused_padding_value":unused_value,
        "original":msg, "encoded":packed,
    }


def numeric_checksum_tests(parsed: list[dict]) -> dict:
    rules = {
        "sum_raw_plus_check_mod128":lambda p:(sum(p["data"])+p["checksum_byte"])%128,
        "sum_packed_plus_check_mod128":lambda p:(sum(p["encoded"])+p["checksum_byte"])%128,
        "sum_message_without_f0_f7_mod128":lambda p:sum(p["original"][1:-1])%128,
        "xor_raw_with_check":lambda p:__import__("functools").reduce(
            lambda a,b:a^b,p["data"],p["checksum_byte"]),
    }
    return {rule:{
        "most_common_values":Counter(fn(p) for p in parsed).most_common(5),
        "unique_results":len(set(fn(p) for p in parsed))
    } for rule,fn in rules.items()}


def infer_layer_model(parsed: list[dict]) -> dict:
    regular = [p for p in parsed if p["size"] >= COMMON_LENGTH+LAYER_LENGTH and
               (p["size"]-COMMON_LENGTH)%LAYER_LENGTH == 0 and
               1 <= (p["size"]-COMMON_LENGTH)//LAYER_LENGTH <= 4]
    if not regular:
        return {"fits": 0}
    records=[]
    for p in regular:
        n=(p["size"]-COMMON_LENGTH)//LAYER_LENGTH
        for j in range(n):
            start=COMMON_LENGTH+j*LAYER_LENGTH
            records.append(p["data"][start:start+LAYER_LENGTH])
    entropy=[]
    for offset in range(LAYER_LENGTH):
        vals=Counter(rec[offset] for rec in records)
        entropy.append({"offset":offset, "distinct":len(vals),
                        "dominant_frequency":round(vals.most_common(1)[0][1]/len(records),4),
                        "zeros":vals[0]})
    return {
        "model":"object_size = 290 + number_of_layers * 232 (hypothesis)",
        "objects_fitting":len(regular),
        "objects_total":len(parsed),
        "counts_by_inferred_layer_number":sorted(Counter(
            (p["size"]-COMMON_LENGTH)//LAYER_LENGTH for p in regular).items()),
        "layer_records_examined":len(records),
        "most_variable_relative_byte_positions":sorted(
            entropy,key=lambda r:(-r["distinct"],r["dominant_frequency"]))[:25],
        "most_constant_relative_byte_positions":[x for x in entropy if x["distinct"]==1][:35],
        "warning":"Size model matches does not, by itself, prove record locations or parameter identities."
    }


def summarize(parsed: list[dict], label: str) -> dict:
    return {
        "package":label,
        "program_count":len(parsed),
        "all_sizes_validated":all(len(p["data"])==p["size"] for p in parsed),
        "all_reencode_compatible_except_padding":all(p["reencode_same_except_padding"] for p in parsed),
        "encoding_forms":sorted(Counter(p["form"] for p in parsed).items()),
        "sizes":sorted(Counter(p["size"] for p in parsed).items()),
        "checksum_hypotheses":numeric_checksum_tests(parsed),
        "inferred_layer_model":infer_layer_model(parsed),
        "sample_programs":[{
            "name":p["name"],"program_id_field":p["program_id_field"],
            "decoded_bytes":p["size"],"encoding_form":p["form"],
            "header_before_data_bytes":p["data_start"],
            "checksum_hex":f"{p['checksum_byte']:02x}",
            "decoded_sha256":hashlib.sha256(p["data"]).hexdigest(),
            "decoded_prefix_hex":p["data"][:24].hex(" "),
            "last_decoded_hex":p["data"][-8:].hex(" "),
            "padding_bits":p["unused_padding_bits"],
            "padding_value":p["unused_padding_value"]
        } for p in parsed[:4]],
        "no_device_validation":"PC2 only, not tested with PC1X"
    }


def main() -> None:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path)
    args=ap.parse_args()
    report={"status":"PC2 object decode experiments; do not transmit to PC1X",
            "packages":{}}
    for label,url in URLS.items():
        messages=get_messages(download(url))
        parsed=[parse_program(m) for m in messages]
        report["packages"][label]=summarize(parsed,label)
    body=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else: print(body)


if __name__=="__main__":
    main()
