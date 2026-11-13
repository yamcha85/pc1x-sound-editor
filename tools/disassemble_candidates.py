#!/usr/bin/env python3
"""Optional Capstone CPU32/68k disassembly triage for static PC1X firmware analysis.

This is not a firmware editor. It doesn't emit complete binary or reassemble
copyrighted machine code. Diagnostic reports contain opcode mnemonics only.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import zipfile
from analyze_firmware import reconstruct_sysex
from probe_sound_engine import decode_stream
from scan_68k_candidates import scan_68k_pairs

def disassemble_windows(payload: bytes, limit: int = 12, max_insns: int = 18) -> list[dict]:
    try:
        from capstone import Cs, CS_ARCH_M68K, CS_MODE_M68K_CPU32, CS_MODE_BIG_ENDIAN
    except ImportError as e:
        raise RuntimeError("Install capstone in the analysis environment") from e
    disasm = Cs(CS_ARCH_M68K, CS_MODE_M68K_CPU32 | CS_MODE_BIG_ENDIAN)
    calls = scan_68k_pairs(payload)["JSR_ABS_LONG"]["first_matches"]
    out = []
    for entry in calls[:limit]:
        start = entry["byte_offset"]
        # An instruction-like 0x4EB9 word alone is not proof of executable code.
        insts = list(disasm.disasm(payload[start:start+96], start, count=max_insns))
        out.append({
            "byte_offset":start,
            "target_hex":entry.get("target_hex"),
            "target_within_24bit_address_space":(
                int(entry["target_hex"],16) <= 0xFFFFFF if entry.get("target_hex") else None),
            "instructions_decoded":len(insts),
            "bytes_decoded":sum(x.size for x in insts),
            "first_mnemonic":insts[0].mnemonic if insts else None,
            "first_eight_mnemonics":[x.mnemonic for x in insts[:8]],
            "contains_return_in_window":any(x.mnemonic in ("rts","rte","rtr") for x in insts),
        })
    return out


def analyze(path: Path) -> dict:
    with zipfile.ZipFile(path) as z:
        files=[n for n in z.namelist() if n.lower().endswith(".mid")]
        if len(files)!=1:
            raise ValueError("Expected 1 MIDI update file")
        messages=reconstruct_sysex(z.read(files[0]))
    candidates=[]
    seen=set()
    for index,m in enumerate(messages):
        sysex=m["data"]
        if len(sysex)!=74919: continue
        digest=__import__("hashlib").sha256(sysex).hexdigest()
        if digest in seen: continue
        seen.add(digest)
        data,_,_=decode_stream(sysex[19:-1],"msb")
        if index not in (9,18,29): continue
        candidates.append({"segment":index,
                           "decode_hypothesis":"MSB 7bit bitstream",
                           "windows":disassemble_windows(data)})
    return {"status":"Diagnostic only; no executable entry point has been established",
            "target_cpu":"Motorola CPU32 / MC68331 (hypothesis for decoded OS)",
            "analysis":candidates}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    content=json.dumps(analyze(args.archive),indent=2)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(content,encoding="utf-8")
    else: print(content)


if __name__=="__main__":
    main()
