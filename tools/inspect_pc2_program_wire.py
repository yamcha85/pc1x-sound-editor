#!/usr/bin/env python3
"""Offline analysis of official PC2 Program SysEx framing (comparison for PC1X).

No MIDI I/O. No patch construction. Metrics and short header fragments only.
The PC2 file format must NOT be assumed compatible with PC1X.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import io
import json
import math
from pathlib import Path
import re
import statistics
import zipfile

from analyze_firmware import reconstruct_sysex
from analyze_pc2_examples import download

URLS = {
    "GMRAM": "https://kurzweil.com/wp-content/uploads/2019/10/GMRAM.zip",
    "PC2Ep": "https://kurzweil.com/wp-content/uploads/2019/10/PC2Ep.zip",
}


def get_messages(data: bytes) -> list[bytes]:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        messages = []
        for name in archive.namelist():
            if name.lower().endswith((".mid", ".midi")):
                messages.extend(x["data"] for x in reconstruct_sysex(archive.read(name)))
        return messages


def read_length_field(msg: bytes) -> int:
    if len(msg) < 13 or msg[0] != 0xf0 or msg[-1] != 0xf7:
        raise ValueError("Not a complete Kurzweil SysEx message")
    return (msg[10] << 7) | msg[11]


def candidate_name_spans(msg: bytes) -> list[dict]:
    # Do not assume where name begins; inspect only the first 80 wire bytes.
    names = []
    for match in re.finditer(rb"[\x20-\x7e]{4,25}", msg[12:80]):
        raw = match.group()
        # Must contain at least 3 alphabetic characters (avoid binary gibberish).
        if sum(65 <= ch <= 90 or 97 <= ch <= 122 for ch in raw) < 3:
            continue
        names.append({"start": 12 + match.start(), "end_exclusive": 12 + match.end(),
                      "text": raw.decode("ascii", "replace")})
    return names[:4]


def checksum_descriptors(messages: list[bytes]) -> dict:
    return {
        "wire_sum_mod128_histogram": Counter(sum(m[1:-1]) % 128 for m in messages).most_common(8),
        "last_data_byte_histogram": Counter(m[-2] for m in messages).most_common(8),
        "sum_before_last_plus_last_mod128": Counter(
            (sum(m[1:-2]) + m[-2]) % 128 for m in messages).most_common(8),
        "sum_before_last_minus_last_mod128": Counter(
            (sum(m[1:-2]) - m[-2]) % 128 for m in messages).most_common(8),
    }


def examine_messages(messages: list[bytes], label: str) -> dict:
    if not messages:
        raise ValueError("No SysEx messages found")
    by_size = defaultdict(list)
    entries = []
    for i, msg in enumerate(messages):
        declared = read_length_field(msg)
        packed_len = (declared * 8 + 6)//7
        delta = len(msg) - packed_len
        names = candidate_name_spans(msg)
        key = declared
        by_size[key].append(i)
        entries.append({
            "number": i, "wire_bytes": len(msg), "declared_14bit_field": declared,
            "expected_7bit_wire_bytes": packed_len,
            "wire_minus_expected": delta,
            "ascii_name_candidates": names,
            # Four candidate trailer sizes; precise data field not yet known.
            "hypothetical_data_start_no_trailer": delta - 1,
            "prefix_40_hex": msg[:40].hex(" "),
            "suffix_8_hex": msg[-8:].hex(" "),
            "byte_12": msg[12], "byte_13": msg[13],
        })
    by_payload = {}
    for size, indexes in sorted(by_size.items()):
        subset = [entries[i] for i in indexes]
        by_payload[str(size)] = {
            "count": len(indexes),
            "length_min": min(e["wire_bytes"] for e in subset),
            "length_max": max(e["wire_bytes"] for e in subset),
            "length_median": statistics.median(e["wire_bytes"] for e in subset),
            "wire_minus_expected_values": sorted(set(e["wire_minus_expected"] for e in subset)),
            "ascii_candidate_start_histogram": Counter(
                n["start"] for e in subset for n in e["ascii_name_candidates"]).most_common(10),
        }
    # Short examples from each observed field size, no complete MIDI dumps.
    examples = []
    for size, indexes in sorted(by_size.items()):
        for i in indexes[:2]:
            examples.append(entries[i])
    return {
        "instrument": label, "messages": len(messages),
        "common_header_offset_0_to_15": [
            {"offset": p, "value_hex": f"{messages[0][p]:02x}"}
            for p in range(16) if all(len(m)>p and m[p]==messages[0][p] for m in messages)
        ],
        "by_declared_length": by_payload,
        "checksum_tests": checksum_descriptors(messages),
        "header_examples": examples,
        "remarks": [
            "Data field location and meaning of 14-bit field remain hypotheses.",
            "Names shown only where matching ASCII occurs; no full patch binary included.",
            "This file compares PC2 objects; it does not establish PC1X compatibility."
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = {"source": "Official Kurzweil PC2 sound packages", "analyses": {}}
    for name, url in URLS.items():
        report["analyses"][name] = examine_messages(get_messages(download(url)), name)
    body = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(body, encoding="utf-8")
    else:
        print(body)


if __name__ == "__main__":
    main()
