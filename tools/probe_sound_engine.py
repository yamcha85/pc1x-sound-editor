#!/usr/bin/env python3
"""Offline PC1X firmware transport encoding probe. Never sends MIDI or flashes hardware.

The 74919-byte OS SysEx message has 19 bytes of leading framing, a 74899-byte
candidate payload and an F7 terminator. At 7 bits per MIDI byte, 74899 bytes
encode at least 65536 bytes. Probe 7bit consecutive bitstreams and mask schemes.
This is hypothesis testing, NOT identification of executable code.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import zlib
import zipfile

from analyze_firmware import reconstruct_sysex
from triage_firmware import unpack_seven_bit, pack_seven_bit

CODE_SIGNATURES = {
    "RTS": bytes.fromhex("4e75"),
    "JSR_ABS": bytes.fromhex("4eb9"),
    "JMP_ABS": bytes.fromhex("4ef9"),
    "LINK": bytes.fromhex("4e56"),
    "MOVEM": bytes.fromhex("48e7"),
}
KEYWORDS = ("KURZ", "VAST", "MABEL", "LISA", "FILTER", "PITCH", "LFO", "ENVELOPE", "SAMPLE", "PROGRAM")


def decode_stream(data: bytes, order: str) -> tuple[bytes, int, int]:
    """Decode concatenated 7-bit bytes to 8-bit values; MSB- or LSB-first.

    Returns (decoded, remaining bits, remaining value). Remaining bits must be
    verified as padding before any particular codec can be considered proven.
    """
    if order not in ("msb", "lsb"):
        raise ValueError("Unsupported order")
    out = bytearray()
    value, bits = 0, 0
    for b in data:
        if b > 0x7f:
            raise ValueError("Non-MIDI data byte in payload")
        if order == "msb":
            value = (value << 7) | b
            bits += 7
            while bits >= 8:
                bits -= 8
                out.append((value >> bits) & 0xff)
                value &= (1 << bits) - 1
        else:
            value |= b << bits
            bits += 7
            while bits >= 8:
                out.append(value & 0xff)
                value >>= 8
                bits -= 8
    return bytes(out), bits, value


def encode_stream(raw: bytes, order: str) -> bytes:
    """Canonical bitstream encoding with zero pad bits."""
    out = bytearray()
    value, bits = 0, 0
    for b in raw:
        if order == "msb":
            value = (value << 8) | b
            bits += 8
            while bits >= 7:
                bits -= 7
                out.append((value >> bits) & 0x7f)
                value &= (1 << bits) - 1
        else:
            value |= b << bits
            bits += 8
            while bits >= 7:
                out.append(value & 0x7f)
                value >>= 7
                bits -= 7
    if bits:
        out.append((value << (7-bits)) if order == "msb" else value)
    return bytes(out)


def diff_stats(actual: bytes, expected: bytes) -> dict:
    mismatch = [i for i, (a, b) in enumerate(zip(actual, expected)) if a != b]
    return {"expected_length": len(expected),
            "mismatches": len(mismatch) + abs(len(actual)-len(expected)),
            "first_mismatch": mismatch[0] if mismatch else (
                min(len(actual), len(expected)) if len(actual) != len(expected) else None),
            "last_mismatch": mismatch[-1] if mismatch else None,
            "full_groups_equal": actual[:-3] == expected[:-3]}


def describe(raw: bytes) -> dict:
    freq = Counter(raw)
    ascii_runs = re.findall(rb"[\x20-\x7e]{6,}", raw)
    return {"bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "zero_pct": round(100*freq[0]/len(raw), 3),
            "high_bit_pct": round(100*sum(v for b,v in freq.items() if b&128)/len(raw), 3),
            "zlib_compressed_ratio": round(len(zlib.compress(raw))/len(raw), 4),
            "ascii_runs_ge6_count": len(ascii_runs),
            "ascii_longest": max((len(s) for s in ascii_runs), default=0),
            "keyword_hit_counts": {k: raw.upper().count(k.encode()) for k in KEYWORDS},
            "m68k_opcode_pair_counts_on_even_offset": {
                key: sum(1 for i in range(0, len(raw)-1, 2) if raw[i:i+2] == op[:2])
                for key, op in CODE_SIGNATURES.items()}}


def probe_message(msg: bytes, number: int) -> dict:
    if len(msg) != 74919 or not msg.startswith(b"\xf0\x07\x00\x30\x01\x04\x02") or msg[-1] != 0xf7:
        raise ValueError("Unexpected OS data segment framing")
    packed = msg[19:-1]
    assert len(packed) == 74899
    record = {"message_index": number, "sys_ex_length": len(msg),
              "transport_header_hex": msg[:19].hex(" "),
              "packed_length": len(packed), "candidates": []}
    for order in ("msb", "lsb"):
        decoded, trailing, value = decode_stream(packed, order)
        repacked = encode_stream(decoded, order)
        record["candidates"].append({
            "name": "bitstream_" + order,
            "padding_bits": trailing, "padding_value": value,
            "padding_zero": value == 0,
            "roundtrip": diff_stats(packed, repacked),
            "metrics": describe(decoded)})
    for position in ("first", "last"):
        for order in ("lsb", "msb"):
            decoded = unpack_seven_bit(packed, position, order)
            repacked = pack_seven_bit(decoded, position, order)
            record["candidates"].append({
                "name": f"mask_{position}_{order}",
                "roundtrip": diff_stats(packed, repacked),
                "metrics": describe(decoded)})
    return record


def analyze(zipfile_path: Path, limit: int = 3) -> dict:
    with zipfile.ZipFile(zipfile_path) as z:
        candidates = [n for n in z.namelist() if n.lower().endswith((".mid",".midi"))]
        if not candidates:
            raise ValueError("No MIDI firmware in ZIP")
        segments = reconstruct_sysex(z.read(candidates[0]))
    data = [(i, s["data"]) for i, s in enumerate(segments) if len(s["data"]) == 74919]
    return {
        "report_kind": "read-only codec hypotheses, not proof of firmware disassembly",
        "archive_midi": candidates[0],
        "logical_data_messages": len(data),
        "tests": [probe_message(raw, i) for i, raw in data[:limit]],
        "further_work": "Locate/check transport checksums and real byte ordering; correlate CPU text/tables with PC1X ROM/ASIC before hypothesizing parameter access."
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--limit", type=int, default=3)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.limit < 1:
        p.error("--limit must be >= 1")
    report = analyze(args.archive, args.limit)
    output = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
