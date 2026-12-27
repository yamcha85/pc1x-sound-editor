"""Verify observed PC1X Form 1 identity in memory and report metadata only."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.pc1x_discovery.engine import HEX, SIZES, decode_observed_program
from tools.pc1x_discovery.preset_alignment import PIANO_SHA256
from tools.probe_sound_engine import decode_stream, encode_stream

CONTEXT = "observed-pc1x-form1"
MAX_BYTES = 1500
IDENTITY = bytes.fromhex("F0 07 00 78 09 01 0A")


def failure_class(error):
    message = str(error).lower()
    if "checksum" in message:
        return "checksum"
    if "padding" in message:
        return "packing_or_padding"
    if "body size" in message or "too short" in message:
        return "body_width_or_frame_length"
    if "name" in message:
        return "name_or_form"
    return "identity_or_envelope"


def first_frame_mismatch(original, rebuilt, prefix_length):
    for offset, (before, after) in enumerate(zip(original, rebuilt)):
        if before != after:
            if offset < 7 or offset == len(original) - 1:
                return "identity_or_envelope"
            if offset < 9 or offset == 12:
                return "selector"
            if offset < 12:
                return "body_width_or_frame_length"
            if offset < prefix_length:
                return "name_or_form"
            if offset == len(original) - 2:
                return "checksum"
            return "packed_body"
    return None if len(original) == len(rebuilt) else "body_width_or_frame_length"


def verify(frame, expected_digest, context):
    digest = sha256(frame).hexdigest()
    outcome = {"status": "FAIL", "sha256": digest, "frame_bytes": len(frame)}
    if context != CONTEXT or not expected_digest or not HEX.fullmatch(expected_digest):
        return {**outcome, "first_mismatch": "missing_or_invalid_context"}
    if digest != expected_digest:
        return {**outcome, "first_mismatch": "input_hash"}
    if len(frame) > MAX_BYTES:
        return {**outcome, "first_mismatch": "body_width_or_frame_length"}
    if len(frame) >= 17 and frame[:7] == IDENTITY and frame[-1] == 0xF7:
        declared = (frame[9] << 14) | (frame[10] << 7) | frame[11]
        terminator = frame.find(b"\0", 13, -2)
        if declared in SIZES and terminator > 13 and len(frame) != terminator + 4 + (declared * 8 + 6) // 7:
            return {**outcome, "first_mismatch": "body_width_or_frame_length"}

    try:
        name, body = decode_observed_program(frame, allow_attested_selector=digest == PIANO_SHA256)
    except ValueError as error:
        return {**outcome, "first_mismatch": failure_class(error)}

    size = len(body)
    # Keep the observed selectors and header flag. Rebuild all other framing from decoded values.
    prefix = b"".join((IDENTITY, bytes((frame[7], frame[8], size >> 14, size >> 7 & 127,
                                       size & 127, frame[12])), name.encode("ascii"), b"\0\x01"))
    packed = encode_stream(body, "msb")
    rebuilt = prefix + packed + bytes((sum(packed) & 127, 0xF7))
    decoded, _, padding = decode_stream(packed, "msb")
    mismatch = first_frame_mismatch(frame, rebuilt, len(prefix))
    if mismatch is None and (decoded != body or padding != 0):
        mismatch = "packed_body"
    return {**outcome, "status": "PASS" if mismatch is None else "FAIL", "body_bytes": size,
            "packed_bytes": len(packed), "first_mismatch": mismatch}


def verified_program(frame):
    """Return a local Form 1 Program after the integrity and selector checks."""
    digest = sha256(frame).hexdigest()
    if verify(frame, digest, CONTEXT)["status"] != "PASS":
        raise ValueError("Unverified Program frame")
    return decode_observed_program(frame, allow_attested_selector=digest == PIANO_SHA256)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frame", type=Path)
    parser.add_argument("--expected-sha256")
    parser.add_argument("--context")
    args = parser.parse_args(argv)
    try:
        with args.frame.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            result = {"status": "FAIL", "first_mismatch": "body_width_or_frame_length"}
        else:
            result = verify(data, args.expected_sha256, args.context)
    except OSError:
        result = {"status": "FAIL", "first_mismatch": "input_unavailable"}
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
