"""Offline comparison of the PC1 v2.02 update framing with archived Program captures."""
import argparse
from io import BytesIO
import itertools
import json
import zipfile
from pathlib import Path

from .firmware import (
    ARCHIVE_202_SHA256, MARKERS, REFERENCE_101_SHA256, cpu32_links,
    decode_reported_form1_frame, layer_fingerprints, marker_offsets, sha,
)
from analyze_firmware import reconstruct_sysex
from probe_sound_engine import decode_stream, encode_stream

PIANO_SHA256 = "c12a0494991cd3d9c4ca6ad2644f9728d1f9e02ac999c3f70353d01159538521"
BLOCK_SIZE = 65536
NAMES = (b"Solar Lead", b"Piano & Strings")


def data_blocks(archive):
    data = archive.read_bytes()
    if sha(data) != ARCHIVE_202_SHA256:
        raise ValueError("expected the inventoried v2.02 archive")
    with zipfile.ZipFile(BytesIO(data)) as z:
        midi, = (name for name in z.namelist() if name.lower().endswith(".mid"))
        frames = [row["data"] for row in reconstruct_sysex(z.read(midi))]
    blocks = frames[1:-1]
    if len(blocks) != 35 or blocks[-4:] != blocks[27:31] or len(set(blocks)) != 31:
        raise ValueError("unexpected block sequence or repeated transfers")
    return blocks[:31]


def aligned_block(frame, expected_base):
    if len(frame) != 74919 or frame[:7] != bytes.fromhex("f0 07 00 30 01 04 02") or frame[-1] != 247:
        raise ValueError("unexpected data frame")
    packed = frame[10:-1]
    raw, bits, trailing = decode_stream(packed, "msb")
    if len(raw) != BLOCK_SIZE + 8 or (bits, trailing) != (4, 0) or encode_stream(raw, "msb") != packed:
        raise ValueError("framing or exact roundtrip mismatch")
    if int.from_bytes(raw[:4], "big") != expected_base:
        raise ValueError("unexpected block address candidate")
    return raw


def phase_payload(raw, phase):
    """Read 64 KiB starting phase bits after the candidate payload boundary."""
    if not 0 <= phase <= 7:
        raise ValueError("expected bit phase 0 through 7")
    bits = int.from_bytes(raw[4:-3], "big")
    mask = (1 << (8 * BLOCK_SIZE)) - 1
    return ((bits >> (8 - phase)) & mask).to_bytes(BLOCK_SIZE, "big")


def primary_records(image):
    anchor = b"Stereo Grand\0"
    if image.count(anchor) != 1:
        raise ValueError("ambiguous primary bank anchor")
    cursor = image.index(anchor) - 6
    records = {}
    for number in range(1, 129):
        ident = int.from_bytes(image[cursor:cursor + 2], "big")
        size = int.from_bytes(image[cursor + 2:cursor + 4], "big")
        if ident != 0xA800 + number or size < 8 or cursor < 0 or cursor + size > len(image):
            raise ValueError("broken primary bank chain")
        record = image[cursor:cursor + size]
        end = record.find(0, 6)
        name = record[6:end]
        if end < 7 or not all(32 <= value < 127 for value in name) or name in records:
            raise ValueError("ambiguous record name")
        records[name] = record
        cursor += size
    # Independent boundary condition for the final record.
    if image[cursor:cursor + 2] != bytes.fromhex("a901"):
        raise ValueError("unexpected header following primary bank")
    return records


def dsp_descriptors(body):
    if len(body) != 1218:
        raise ValueError("expected recorded four-layer geometry")
    fields = [body[i + 182:i + 230] for i in range(290, len(body), 232)]
    if any(tuple(field[::16]) != MARKERS for field in fields) or len(set(fields)) != 4:
        raise ValueError("unexpected or indistinguishable DSP descriptors")
    return fields


def match_descriptors(record, fields):
    offsets = sorted(marker_offsets(record, MARKERS))
    observed = [record[i:i + 48] for i in offsets]
    return dict(marker_groups=len(offsets), ordered_exact_matches=sum(a == b for a, b in zip(observed, fields)),
                full_ordered_match=observed == fields,
                non_overlapping=all(b - a >= 48 for a, b in zip(offsets, offsets[1:])),
                permuted_full_matches=sum(list(p) == observed for p in itertools.permutations(fields)
                                          if list(p) != fields))


def probe(archive, solar, piano):
    bodies = {}
    for name, path, digest in zip(NAMES, (solar, piano), (REFERENCE_101_SHA256, PIANO_SHA256)):
        frame = path.read_bytes()
        if sha(frame) != digest:
            raise ValueError("wrong reference capture")
        parsed = decode_reported_form1_frame(frame)
        if not parsed["prefix"].endswith(b"\0" + name + b"\0\x01"):
            raise ValueError("capture name mismatch")
        bodies[name] = parsed["decoded_body"]

    frames = data_blocks(archive)
    blocks = [aligned_block(frame, i * BLOCK_SIZE) for i, frame in enumerate(frames, 1)]
    image = b"".join(block[4:-4] for block in blocks)
    records = primary_records(image)
    windows = layer_fingerprints(bodies[NAMES[0]])
    # Compare all eight phases on identical lengths and frame order.
    phases = {}
    for phase in range(8):
        candidate = image if phase == 0 else b"".join(phase_payload(block, phase) for block in blocks)
        phases[str(phase)] = dict(solar_windows=sum(w in candidate for w in windows),
                                  unique_names=sum(candidate.count(n + b"\0") == 1 for n in NAMES))
    objects = {}
    for name, other in (NAMES, NAMES[::-1]):
        fields = dsp_descriptors(bodies[name])
        objects[name.decode()] = dict(
            **match_descriptors(records[name], fields),
            swapped_program_exact_matches=match_descriptors(records[other], fields)["ordered_exact_matches"],
        )
    return dict(archive_sha256=ARCHIVE_202_SHA256, solar_sha256=REFERENCE_101_SHA256, piano_sha256=PIANO_SHA256,
                unique_blocks=len(frames), exact_packed_roundtrips=len(frames), terminal_padding_bits=4,
                primary_length_chained_records=len(records), reference_windows=len(windows), phase_controls=phases,
                objects=objects, cpu32_address_screen=cpu32_links(image, BLOCK_SIZE))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for source in ("archive", "solar", "piano"):
        parser.add_argument(source, type=Path)
    args = parser.parse_args()
    print(json.dumps(probe(args.archive, args.solar, args.piano), indent=2))


if __name__ == "__main__":
    main()
