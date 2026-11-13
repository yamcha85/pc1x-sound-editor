#!/usr/bin/env python3
"""Verify the 7-bit SysEx xsum field in official Kurzweil PC2 Program examples.

Read-only. Tests the published Kurzweil K2600/KSP8 rule:
xsum = sum(encoded MIDI bytes in the *data field*) & 0x7F.
Similar hardware lineage does not itself prove PC1X compatibility.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path

from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import URLS, get_messages
from analyze_pc2_examples import download

def checksum_candidates(record: dict) -> dict[str, int]:
    encoded = record["encoded"]
    decoded = record["data"]
    message = record["original"]
    return {
        "encoded_sum_mod128": sum(encoded) & 0x7F,
        "decoded_sum_mod128": sum(decoded) & 0x7F,
        "encoded_sum_neg_mod128": (-sum(encoded)) & 0x7F,
        "payload_xor": __import__("functools").reduce(lambda a,b:a^b, encoded, 0) & 0x7F,
        "all_message_before_xsum_mod128": sum(message[1:-2]) & 0x7F,
    }

def analyze_packages() -> dict:
    results = {}
    for label, url in URLS.items():
        records = [parse_program(msg) for msg in get_messages(download(url))]
        rules = [checksum_candidates(r) for r in records]
        checked = {}
        for rule in rules[0]:
            match = [r[rule] == obj["checksum_byte"] for r,obj in zip(rules,records)]
            differences = Counter((r[rule]-obj["checksum_byte"])&0x7F
                                  for r,obj in zip(rules,records))
            checked[rule]={"matched":sum(match), "total":len(records),
                           "all_match":all(match),
                           "difference_distribution":differences.most_common(4)}
        results[label] = {
            "messages":len(records),
            "encoding_forms":dict(Counter(r["form"] for r in records)),
            "checksum_rule_results":checked,
            "trailing_padding_nonzero_count":sum(
                r["unused_padding_value"] != 0 for r in records),
            "trailing_padding_values":dict(Counter(
                r["unused_padding_value"] for r in records))
        }
    return {
        "status":"offline comparison of PC2 object dumps; not a PC1X LOAD specification",
        "source":"K2600/KSP8 SysEx reference: xsum is sum(data MIDI bytes) mod 128",
        "results":results
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args=parser.parse_args()
    report=json.dumps(analyze_packages(),indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(report,encoding="utf-8")
    else:
        print(report)

if __name__=="__main__":
    main()
