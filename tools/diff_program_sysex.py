#!/usr/bin/env python3
"""Compare two exported MIDI SysEx program messages without transmitting data.

Use for controlled experiments on an unimportant, backed-up PC1X user Program.
Report changed byte offsets, XOR masks and local byte values; no full dump.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from analyze_firmware import reconstruct_sysex

def parse_raw_syx(data: bytes) -> list[bytes]:
    messages=[]
    p=0
    while p < len(data):
        if data[p]!=0xf0:
            raise ValueError(f"Expected F0 at byte offset {p}")
        end=data.find(b"\xf7",p+1)
        if end<0:
            raise ValueError("SysEx message without F7 terminator")
        msg=data[p:end+1]
        if any(byte>=0x80 for byte in msg[1:-1]):
            raise ValueError("Invalid 7-bit MIDI SysEx payload")
        messages.append(msg)
        p=end+1
    return messages

def read_messages(path: Path) -> list[bytes]:
    raw=path.read_bytes()
    if raw.startswith(b"MThd"):
        return [m["data"] for m in reconstruct_sysex(raw)]
    if raw.startswith(b"\xf0"):
        return parse_raw_syx(raw)
    raise ValueError("Expected Standard MIDI File (.mid) or raw SysEx (.syx)")

def contiguous_ranges(offsets: list[int]) -> list[list[int]]:
    if not offsets: return []
    ranges=[[offsets[0], offsets[0]]]
    for i in offsets[1:]:
        if i == ranges[-1][1]+1:
            ranges[-1][1]=i
        else:
            ranges.append([i,i])
    return ranges

def compare(a: bytes,b: bytes,max_changes: int=100)->dict:
    if not (a.startswith(b"\xf0") and b.startswith(b"\xf0")
            and a.endswith(b"\xf7") and b.endswith(b"\xf7")):
        raise ValueError("Both messages must be complete SysEx")
    common=min(len(a),len(b))
    changed=[i for i in range(common) if a[i]!=b[i]]
    details=[{"offset":i,"before":f"{a[i]:02x}","after":f"{b[i]:02x}",
              "xor_mask":f"{a[i]^b[i]:02x}"} for i in changed[:max_changes]]
    return {"baseline_bytes":len(a),"variant_bytes":len(b),
            "baseline_sha256":hashlib.sha256(a).hexdigest(),
            "variant_sha256":hashlib.sha256(b).hexdigest(),
            "different_byte_count_in_common_span":len(changed),
            "length_difference":len(b)-len(a),
            "changed_ranges_in_common_span":contiguous_ranges(changed),
            "first_changed_bytes":details,
            "changes_truncated":len(changed)>max_changes,
            "warning":"Offsets are hypotheses. A changed checksum or header can appear even if only one sound parameter changes."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("baseline",type=Path)
    p.add_argument("variant",type=Path)
    p.add_argument("--message-index",type=int,default=0)
    p.add_argument("--output",type=Path)
    p.add_argument("--max-changes",type=int,default=100)
    args=p.parse_args()
    if args.message_index<0 or args.max_changes<0:
        p.error("Indices must be nonnegative")
    aa=read_messages(args.baseline)
    bb=read_messages(args.variant)
    if args.message_index>=min(len(aa),len(bb)):
        p.error("Selected message index not present in both files")
    report=json.dumps(compare(aa[args.message_index],bb[args.message_index],
                              max_changes=args.max_changes),indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(report,encoding="utf-8")
    else: print(report)

if __name__=="__main__":
    main()
