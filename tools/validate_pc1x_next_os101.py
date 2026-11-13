#!/usr/bin/env python3
"""Offline validation of PC1X Next OS 1.01 Program SysEx observations.

No MIDI output, no firmware flashing and no proprietary dump bytes exported.
The archived hashes are external lab attestations until original .syx files
are supplied to this script. The parser only verifies the *observed corpus*;
it is not a general PC1X serializer or proof of playback semantics.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from analyze_firmware import reconstruct_sysex
from diff_program_sysex import parse_raw_syx
from probe_sound_engine import decode_stream

DEFAULT_EVIDENCE = Path("evidence/pc1x-next-os101-solar-lead.json")


def read_single_sysex(path: Path) -> bytes:
    raw = path.read_bytes()
    if raw.startswith(b"MThd"):
        messages = [s["data"] for s in reconstruct_sysex(raw)]
    else:
        messages = parse_raw_syx(raw)
    if len(messages) != 1:
        raise ValueError(f"{path}: expected exactly one complete SysEx message, found {len(messages)}")
    return messages[0]


def decode_reported_form1_frame(message: bytes, body_size: int = 1218) -> dict:
    """Locate the packed body *from the tail*; do not assume a PC2 header.

    Assumes that the tested PC1X object has F7 preceded by a 7-bit checksum
    and body encoded as a 7-bit MSB-first bitstream. This must be verified
    independently for any other Program length or firmware version.
    """
    if not message.startswith(b"\xf0\x07") or not message.endswith(b"\xf7"):
        raise ValueError("Expected Kurzweil SysEx F0 07 ... F7")
    packed_len = math.ceil(body_size * 8 / 7)
    prefix_len = len(message) - packed_len - 2
    if prefix_len < 12:
        raise ValueError("Message too short to contain expected body and header")
    encoded = message[prefix_len:-2]
    if any(x >= 128 for x in encoded):
        raise ValueError("Invalid MIDI data byte")
    body, trailing_bits, trailing_value = decode_stream(encoded, "msb")
    if len(body) != body_size:
        raise ValueError(f"Unexpected decoded size: {len(body)}")
    checksum_ok = (sum(encoded) & 127) == message[-2]
    if not checksum_ok:
        raise ValueError("Encoded data checksum does not match observed Kurzweil rule")
    return {
        "frame_sha256": hashlib.sha256(message).hexdigest(),
        "frame_bytes": len(message),
        "prefix_bytes": prefix_len,
        "encoded_body_bytes": len(encoded),
        "decoded_body_bytes": len(body),
        "checksum_verified": checksum_ok,
        "trailing_bits": trailing_bits,
        "trailing_value": trailing_value,
        "decoded_body": body,
        "prefix": message[:prefix_len],
    }


def delta(base: dict, changed: dict) -> dict:
    if len(base["decoded_body"]) != len(changed["decoded_body"]):
        raise ValueError("Mismatched body sizes")
    diff = [
        {"decoded_offset": i, "before": a, "after": b,
         "before_hex": f"{a:02x}", "after_hex": f"{b:02x}"}
        for i, (a, b) in enumerate(zip(base["decoded_body"], changed["decoded_body"]))
        if a != b
    ]
    return {
        "decoded_byte_differences": len(diff),
        "changes": diff[:60],
        "changes_truncated": len(diff) > 60,
        "unchanged_sysex_prefix": base["prefix"] == changed["prefix"],
        "same_wire_length": base["frame_bytes"] == changed["frame_bytes"],
    }


def analyze(baseline_msg: bytes, keymap_msg: bytes, filter_msg: bytes, evidence: dict,
            enforce_hashes: bool = True) -> dict:
    expected_size = evidence["backup"]["decoded_body_bytes"]
    measurements = {
        "baseline": decode_reported_form1_frame(baseline_msg, expected_size),
        "candidate_keymap_453": decode_reported_form1_frame(keymap_msg, expected_size),
        "candidate_filter_474": decode_reported_form1_frame(filter_msg, expected_size),
    }
    expected_hashes = {
        "baseline": evidence["backup"]["sha256"],
        **{x["label"]: x["returned_sysex_sha256"]
           for x in evidence["single_byte_experiments"]}
    }
    hashes = {
        name: {
            "computed": obj["frame_sha256"],
            "external_report": expected_hashes[name],
            "matches_external_report": obj["frame_sha256"] == expected_hashes[name]
        } for name, obj in measurements.items()
    }
    if enforce_hashes and not all(h["matches_external_report"] for h in hashes.values()):
        raise ValueError("One or more files do not match reported hashes; wrong files or altered corpus")
    diffs = {
        "candidate_keymap_453": delta(measurements["baseline"], measurements["candidate_keymap_453"]),
        "candidate_filter_474": delta(measurements["baseline"], measurements["candidate_filter_474"]),
    }
    for experiment in evidence["single_byte_experiments"]:
        key = experiment["label"]
        field = experiment["decoded_offset"]
        observed = diffs[key]["changes"]
        before_expected = experiment.get("before_decimal", int(experiment["before_hex"], 16)
                                         if "before_hex" in experiment else None)
        after_expected = experiment.get("after_decimal", int(experiment["after_hex"], 16)
                                        if "after_hex" in experiment else None)
        diffs[key]["exactly_reported_single_byte_change"] = (
            diffs[key]["decoded_byte_differences"] == 1
            and len(observed) == 1
            and observed[0]["decoded_offset"] == field
            and observed[0]["before"] == before_expected
            and observed[0]["after"] == after_expected
        )
    # Identifiers at a stride of 232 are only *candidates*.
    candidate_ids = {
        name: [obj["decoded_body"][453 + 232*i] for i in range(4)]
        for name, obj in measurements.items()
    }
    return {
        "source_evidence": "evidence/pc1x-next-os101-solar-lead.json",
        "hardware_os_reported": evidence["instrument"]["os_version_reported"],
        "independent_local_file_checks_passed": all(h["matches_external_report"] for h in hashes.values()),
        "files_sha256": hashes,
        "frames": {
            name: {k:v for k,v in obj.items() if k not in ("decoded_body", "prefix")}
            for name,obj in measurements.items()
        },
        "diffs": diffs,
        "candidate_layer_id_values_at_offsets_453_685_917_1149": candidate_ids,
        "limitations": [
            "Verifies local dumped bytes only, not the instrument's actual DSP/audio behavior.",
            "Returned frames being identical does not prove a filter/keymap parameter meaning.",
            "OS 1.01 results cannot be generalized to the separate OS 2.02 update image.",
            "No MIDI is transmitted and no Program is installed by this tool.",
        ]
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--baseline", type=Path, required=True, help="User 001 backup .syx or .mid")
    ap.add_argument("--keymap", type=Path, required=True, help="Device-returned variant of byte 453")
    ap.add_argument("--filter", type=Path, required=True, help="Device-returned variant of byte 474")
    ap.add_argument("--evidence", type=Path, default=DEFAULT_EVIDENCE)
    ap.add_argument("--output", type=Path, help="Write only JSON metadata, not Program payload")
    args = ap.parse_args()
    evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
    result = analyze(read_single_sysex(args.baseline),
                     read_single_sysex(args.keymap),
                     read_single_sysex(args.filter),
                     evidence)
    body = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(body, encoding="utf-8")
    else:
        print(body)


if __name__ == "__main__":
    main()
