#!/usr/bin/env python3
"""Triaging possible 7-to-8-bit packing inside PC1X OS update SysEx.

Offline only. No MIDI transmission, no flash, no redistributing firmware.
This tool compares hypotheses; its metrics do NOT prove CPU instruction layout.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import zipfile
import zlib

from analyze_firmware import reconstruct_sysex


def unpack_seven_bit(data: bytes, mask_position: str, bit_order: str) -> bytes:
    """For each group of up to seven 7-bit data bytes and one mask, restore MSBs."""
    if mask_position not in ("first", "last") or bit_order not in ("lsb", "msb"):
        raise ValueError("Unknown packing hypothesis")
    out = bytearray()
    for p in range(0, len(data), 8):
        group = data[p:p + 8]
        if len(group) < 2:
            raise ValueError("Incomplete 7-bit pack group")
        mask = group[0] if mask_position == "first" else group[-1]
        vals = group[1:] if mask_position == "first" else group[:-1]
        for i, v in enumerate(vals):
            bit = i if bit_order == "lsb" else 6 - i
            out.append(v | (((mask >> bit) & 1) << 7))
    return bytes(out)


def pack_seven_bit(data: bytes, mask_position: str, bit_order: str) -> bytes:
    """Inverse of unpack_seven_bit, used only to validate candidate roundtrips."""
    out = bytearray()
    for p in range(0, len(data), 7):
        group = data[p:p + 7]
        mask = 0
        low = bytearray()
        for i, v in enumerate(group):
            bit = i if bit_order == "lsb" else 6 - i
            mask |= ((v >> 7) & 1) << bit
            low.append(v & 0x7f)
        out.extend(bytes([mask]) + low if mask_position == "first" else low + bytes([mask]))
    return bytes(out)


def metrics(raw: bytes) -> dict:
    if not raw:
        raise ValueError("Empty payload")
    interesting_68k = {
        "RTS_4E75": b"\x4e\x75",
        "JSR_ABS_4EB9": b"\x4e\xb9",
        "JMP_ABS_4EF9": b"\x4e\xf9",
        "LINK_4E56": b"\x4e\x56",
        "MOVEM_48E7": b"\x48\xe7",
    }
    histogram = Counter(raw)
    return {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "zeros_pct": round(histogram[0] * 100 / len(raw), 2),
        "high_bit_pct": round(sum(n for b, n in histogram.items() if b > 127) * 100 / len(raw), 2),
        "zlib_ratio": round(len(zlib.compress(raw, 6)) / len(raw), 4),
        "big_endian_68k_opcode_hints": {
            name: raw.count(opcode) for name, opcode in interesting_68k.items()
        },
    }


def inspect(path: Path, limit: int = 3) -> dict:
    with zipfile.ZipFile(path) as archive:
        mid_files = [x for x in archive.namelist() if x.lower().endswith((".mid", ".midi"))]
        if not mid_files:
            raise ValueError("Archive contains no MIDI file")
        midi = archive.read(mid_files[0])
    messages = reconstruct_sysex(midi)
    data = [m["data"] for m in messages
            if len(m["data"]) == 74919 and m["data"][:7] == b"\xf0\x07\x00\x30\x01\x04\x02"]
    if not data:
        raise ValueError("No expected 74919-byte OS data segments")
    all_results = []
    # A 64-KiB frame wrapped into 74899 bytes by standard 7-bit grouping.
    # 74919 - 1(F0) - 18(transport header) - 74899(data) - 1(F7) = 0.
    for block_id, message in enumerate(data[:limit], start=1):
        packed = message[19:-1]
        result = {"segment": block_id, "source_length": len(message),
                  "candidate_packed_bytes": len(packed),
                  "prefix_hex": message[:19].hex(" "),
                  "decode_hypotheses": []}
        for position in ("first", "last"):
            for order in ("lsb", "msb"):
                out = unpack_seven_bit(packed, position, order)
                rebuilt = pack_seven_bit(out, position, order)
                hypothesis = {"mask_position": position, "bit_order": order,
                              "repack_identical": packed == rebuilt,
                              "measurements": metrics(out)}
                result["decode_hypotheses"].append(hypothesis)
        all_results.append(result)
    return {"description": "Static hypotheses only; no proof of sound parameter access",
            "file": mid_files[0], "number_of_os_data_segments": len(data),
            "hypothesized_decoded_block_size": 65536, "blocks": all_results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    report = inspect(args.archive, args.limit)
    body = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(body + "\n", encoding="utf-8")
    print(body)


if __name__ == "__main__":
    main()
