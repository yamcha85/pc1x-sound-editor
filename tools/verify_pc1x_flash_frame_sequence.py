#!/usr/bin/env python3
"""Inspect the PC1X OS v2.02 Flash transport frame indexing.

Reads official ZIP containing MIDI data, never sends MIDI to a device.
Interpretation as flash addresses or 2 KiB units is ONLY a hypothesis.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

from analyze_firmware import reconstruct_sysex


def decode21(bytes3: bytes) -> int:
    if len(bytes3)!=3 or any(b>127 for b in bytes3):
        raise ValueError("Expected 3 MIDI-safe 7-bit digits")
    return (bytes3[0]<<14)|(bytes3[1]<<7)|bytes3[2]


def analyze_messages(messages: list[bytes]) -> dict:
    if len(messages)!=37:
        raise ValueError(f"Expected header, 35 frames, footer, found {len(messages)}")
    header,footer=messages[0],messages[-1]
    if not (header[:7]==b"\xf0\x07\x00\x30\x01\x04\x01"
            and footer[:7]==b"\xf0\x07\x00\x30\x01\x04\x00"):
        raise ValueError("Unexpected envelope frame types")
    frames=messages[1:-1]
    if any(len(m)!=74919 or m[:7]!=b"\xf0\x07\x00\x30\x01\x04\x02"
           for m in frames):
        raise ValueError("Unexpected data frame size or message type")
    observed=[decode21(m[10:13]) for m in frames]
    expected=[32*i for i in range(1,32)]+[32*i for i in range(28,32)]
    digests=[hashlib.sha256(frame).hexdigest() for frame in frames]
    return {
        "source":"PC1X_COMB202.zip pc1xcomb202.mid; OS + Preset Objects",
        "header_type":1, "data_type":2, "footer_type":0,
        "frame_count":len(frames),
        "fixed_first_ten_data_frame_bytes":frames[0][:10].hex(" "),
        "all_first_ten_identical":all(m[:10]==frames[0][:10] for m in frames),
        "candidate_three_byte_index_offsets":[10,11,12],
        "index_base128_values":observed,
        "indices_match_32x_1_to_31_plus_repeat_last_four":observed==expected,
        "first31_consecutive_deltas":[observed[i+1]-observed[i] for i in range(30)],
        "repeated_frame_pairs":[{"message_a":x+1,"message_b":y+1,
                                 "same_bytes":frames[x]==frames[y]}
                                for x,y in ((27,31),(28,32),(29,33),(30,34))],
        "footer_contains_no_data_payload":len(footer)==13,
        "not_proven":[
            "Whether index field is a Flash byte address, block number, progress counter or other measurement.",
            "Whether the stride of 32 corresponds to 64 KiB blocks of 2 KiB units.",
            "Meaning and checksum of bytes 13..18.",
            "Location of the Preset Objects inside the decoded firmware memory.",
        ],
    }


def inspect_archive(path: Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        names=[n for n in archive.namelist() if n.lower().endswith(".mid")]
        if len(names)!=1:
            raise ValueError("Expected one MIDI OS image")
        messages=[x["data"] for x in reconstruct_sysex(archive.read(names[0]))]
    return analyze_messages(messages)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    body=json.dumps(inspect_archive(args.archive),indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(body,encoding="utf-8")
    else:
        print(body)


if __name__=="__main__":
    main()
