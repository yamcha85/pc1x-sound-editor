#!/usr/bin/env python3
"""Map PC1X OS SysEx transport blocks, read-only. Report metadata, not firmware.

This does not prove the 7-bit decoding is the actual on-device decoder.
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
from probe_sound_engine import decode_stream

def longest_run(data: bytes, predicate) -> dict:
    """Return length, character diversity and SHA-256 of a maximal matching run."""
    best_start, best_len, start = 0, 0, None
    for i, b in enumerate(data):
        if predicate(b):
            if start is None:
                start = i
        elif start is not None:
            if i-start > best_len:
                best_start, best_len = start, i-start
            start = None
    if start is not None and len(data)-start > best_len:
        best_start, best_len = start, len(data)-start
    sample = data[best_start:best_start+best_len]
    return {"offset":best_start, "length":best_len,
            "distinct_bytes":len(set(sample)),
            "sha256":hashlib.sha256(sample).hexdigest(),
            "most_common_bytes": [[f"{b:02x}",n] for b,n in Counter(sample).most_common(4)]}

def word_tokens(data: bytes) -> list[str]:
    """Return up to 12 printable alphabetic tokens, no strings of firmware output."""
    found = re.findall(rb"[A-Za-z][A-Za-z0-9_\-]{4,23}", data)
    seen = set()
    result = []
    for b in found:
        try:
            term = b.decode("ascii")
        except UnicodeDecodeError:
            continue
        if term not in seen:
            seen.add(term)
            result.append(term)
        if len(result) == 12:
            break
    return result

def analyze(zip_path: Path) -> dict:
    with zipfile.ZipFile(zip_path) as z:
        midi_files = [x for x in z.namelist() if x.lower().endswith((".mid", ".midi"))]
        if len(midi_files) != 1:
            raise ValueError("Expected exactly one firmware MIDI file")
        messages = reconstruct_sysex(z.read(midi_files[0]))
    frames = [(i, m["data"]) for i,m in enumerate(messages) if len(m["data"]) == 74919]
    if len(frames) != 35:
        raise ValueError("Expected 35 SysEx transport data blocks")
    output = {"status":"Static analysis only; executable format unknown",
              "midi_file":midi_files[0], "data_segments":len(frames),
              "first_frame_len":len(frames[0][1]),"blocks":[]}
    seen = {}
    for index,msg in frames:
        if not msg.startswith(b"\xf0\x07\x00\x30\x01\x04\x02") or msg[-1] != 0xf7:
            raise ValueError(f"Unexpected framing in block {index}")
        decoded, padding_bits, padding_value = decode_stream(msg[19:-1], "msb")
        if len(decoded) != 65536:
            raise ValueError(f"Wrong decoded length in block {index}")
        digest = hashlib.sha256(decoded).hexdigest()
        histogram = Counter(decoded)
        original_sha = hashlib.sha256(msg).hexdigest()
        prev = seen.get(original_sha)
        if prev is None:
            seen[original_sha] = index
        output["blocks"].append({
            "message_index":index,
            "frame_header_hex":msg[:19].hex(" "),
            "frame_sha256":original_sha,
            "identical_to_message":prev,
            "decoded_candidate_sha256":digest,
            "candidate_length":len(decoded),
            "trailing_5_bits":padding_value,
            "padding_bit_count":padding_bits,
            "zero_pct":round(100*histogram[0]/len(decoded),3),
            "ff_pct":round(100*histogram[255]/len(decoded),3),
            "zlib_ratio":round(len(zlib.compress(decoded))/len(decoded),4),
            "longest_printable_run":longest_run(decoded,lambda b:32<=b<=126),
            "longest_zero_run":longest_run(decoded,lambda b:b==0),
            "ascii_tokens_sample":word_tokens(decoded),
            "m68k_rts_even_count":sum(1 for p in range(0,len(decoded)-1,2) if decoded[p:p+2] == b"\x4e\x75"),
            "m68k_jsr_even_count":sum(1 for p in range(0,len(decoded)-1,2) if decoded[p:p+2] == b"\x4e\xb9"),
            "m68k_link_even_count":sum(1 for p in range(0,len(decoded)-1,2) if decoded[p:p+2] == b"\x4e\x56")
        })
    output["unique_frame_count"]=len(seen)
    return output

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    report=json.dumps(analyze(args.archive),indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(report,encoding="utf-8")
    else:
        print(report)

if __name__=="__main__":
    main()
