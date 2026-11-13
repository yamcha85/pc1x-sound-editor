#!/usr/bin/env python3
"""Find Motorola 68k instruction *candidates* in decoded PC1X OS data.

No disassembler, no transfer to device. Only statistical and offset evidence.
An opcode-shaped word in arbitrary data is not proof of executable code.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
from analyze_firmware import reconstruct_sysex
from probe_sound_engine import decode_stream

PATTERNS = {
    "JSR_ABS_LONG": b"\x4e\xb9",
    "JMP_ABS_LONG": b"\x4e\xf9",
    "RTS": b"\x4e\x75",
    "LINK_A6": b"\x4e\x56",
    "MOVEM_SAVE": b"\x48\xe7"
}


def scan_68k_pairs(payload: bytes, limit_per_opcode: int = 30) -> dict:
    findings = {}
    for opcode, pattern in PATTERNS.items():
        offsets = [i for i in range(0, len(payload)-1, 2) if payload[i:i+2] == pattern]
        entries = []
        for off in offsets[:limit_per_opcode]:
            r = {"byte_offset":off}
            if opcode in ("JSR_ABS_LONG", "JMP_ABS_LONG") and off+6 <= len(payload):
                raw_target = int.from_bytes(payload[off+2:off+6], "big")
                r["target_hex"] = f"0x{raw_target:08X}"
                r["target_within_4MiB"] = raw_target < 4*1024*1024
            entries.append(r)
        findings[opcode] = {"count":len(offsets), "first_matches":entries}
    return findings


def analyze(path: Path) -> dict:
    with zipfile.ZipFile(path) as z:
        midis=[n for n in z.namelist() if n.lower().endswith((".mid",".midi"))]
        if len(midis)!=1:
            raise ValueError("Expected one MIDI file")
        segments=reconstruct_sysex(z.read(midis[0]))
    result={"status":"Hypothesis: 7-bit MSB-first. No decoded CPU code has yet been verified.",
            "block_size":65536, "blocks":[]}
    seen=set()
    for i,s in enumerate(segments):
        m=s["data"]
        if len(m)!=74919: continue
        h=hashlib.sha256(m).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        raw,_,_=decode_stream(m[19:-1],"msb")
        result["blocks"].append({
            "message_index":i,
            "sha256":hashlib.sha256(raw).hexdigest(),
            "first_16_hex":raw[:16].hex(" "),
            "last_16_hex":raw[-16:].hex(" "),
            "nonzero_byte_count":sum(v!=0 for v in raw),
            "m68k_opcode_candidates":scan_68k_pairs(raw),
        })
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    result=json.dumps(analyze(args.archive),indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result,encoding="utf-8")
    else:
        print(result)


if __name__=="__main__":
    main()
