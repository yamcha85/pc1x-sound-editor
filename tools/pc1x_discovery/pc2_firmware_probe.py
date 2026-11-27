"""Reconstruct and fingerprint the official PC2 v4.00 update locally."""

import argparse
from collections import Counter
from io import BytesIO
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from .local_output import new_output

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from analyze_firmware import reconstruct_sysex
from probe_sound_engine import decode_stream, encode_stream

ARCHIVE_SHA = "c5275523a2e9320d65576cc4caecec2ead8d2d3dc91e4a0e448201f683b89453"
MIDI_PATH = "pc2orch400/pc2orch400.mid"
LABELS = (b"Classic E Piano", b"Retro Roto", b"LOWPASS", b"LoPass", b"2POLE")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def decode(archive):
    raw = archive.read_bytes()
    if sha(raw) != ARCHIVE_SHA:
        raise ValueError("unexpected PC2 v4.00 archive hash")
    with ZipFile(BytesIO(raw)) as container:
        midi = container.read(MIDI_PATH)
    frames = [event["data"] for event in reconstruct_sysex(midi)]
    blocks = frames[1:-1]
    if (len(frames) != 33 or len(blocks) != 31
            or len(frames[0]) != 39 or len(frames[-1]) != 13):
        raise ValueError("unexpected update framing")
    contents = []
    for number, frame in enumerate(blocks, 1):
        if len(frame) != 74919 or frame[:7] != bytes.fromhex("f0 07 00 30 01 04 02") or frame[-1] != 247:
            raise ValueError("unexpected update block")
        block, padding, trailing = decode_stream(frame[10:-1], "msb")
        if (len(block) != 65544 or (padding, trailing) != (4, 0)
                or encode_stream(block, "msb") != frame[10:-1]
                or int.from_bytes(block[:4], "big") != number * 65536):
            raise ValueError("update block roundtrip or address mismatch")
        contents.append(block[4:-4])
    return midi, b"".join(contents)


def inspect(image):
    from . import cpu32_trace as cpu
    from . import preset_alignment as alignment
    # This is a preliminary screen, not an assertion that this map or CPU is correct.
    base = 65536
    candidate = cpu.Image(image, base)
    entries = cpu.framed_entries(candidate)
    routines, starts = cpu.recover(candidate, entries)
    maps = cpu.map_checks(candidate, starts, entries, (0, 2, 0x100))
    uppercase = image.upper()
    rooted_references = 0
    direct_references = 0
    position = 0
    while True:
        found = uppercase.find(b"LOWPASS", position)
        if found < 0:
            break
        address = (base + found).to_bytes(4, "big")
        for offset in range(0, len(image) - 3, 2):
            if image[offset:offset + 4] != address:
                continue
            direct_references += 1
            if any((instruction := starts.get(base + offset - delta))
                   and instruction.address <= base + offset
                   and base + offset + 4 <= instruction.address + instruction.size
                   for delta in (2, 4)):
                rooted_references += 1
        position = found + 1
    cursor = image.index(b"Stereo Grand\0") - 6
    anchors = {}
    seen = set()
    for number in range(1, 129):
        ident = int.from_bytes(image[cursor:cursor + 2], "big")
        size = int.from_bytes(image[cursor + 2:cursor + 4], "big")
        if ident != 0xa800 + number or size < 8 or cursor + size > len(image):
            raise ValueError("PC2 candidate bank chain is invalid")
        record = image[cursor:cursor + size]
        end = record.find(b"\0", 6)
        if end < 7:
            raise ValueError("invalid candidate name")
        name = record[6:end]
        if name in seen:
            raise ValueError("duplicate candidate bank name")
        seen.add(name)
        if name in LABELS[:2]:
            offsets = sorted(alignment.marker_offsets(record, alignment.MARKERS))
            offsets = [offset for offset in offsets if offset + 48 <= len(record)]
            anchors[name.decode()] = dict(record_bytes=size, candidate_descriptor_groups=len(offsets),
                                          first_selector_distinct=len({record[i + 1] for i in offsets}),
                                          second_selector_distinct=len({record[i + 17] for i in offsets}))
        cursor += size
    if len(anchors) != 2:
        raise ValueError("both documented names must occur in the candidate bank")
    return dict(
        candidate_base=base, framed_entries=len(entries), reachable_instructions=len(starts),
        map_tests=maps,
        labels={label.decode("ascii"): image.upper().count(label.upper()) for label in LABELS},
        candidate_bank=dict(sequential_records=128, unique_names=len(seen), following_family=hex(image[cursor]),
                            anchors=anchors),
        lowpass_absolute_reference_words=direct_references,
        lowpass_rooted_instruction_references=rooted_references,
        selector_to_display_verified=False, architecture_verified=False, writability=0,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--local-image", type=Path)
    args = parser.parse_args()
    try:
        if args.local_image:
            target = new_output(args.local_image, private=True, inputs=(args.archive,))
        midi, image = decode(args.archive)
        if args.local_image:
            with target.open("xb") as handle:
                handle.write(image)
        result = inspect(image)
        result.update(archive_sha256=ARCHIVE_SHA, midi_sha256=sha(midi), image_sha256=sha(image),
                      midi_bytes=len(midi), image_bytes=len(image), blocks=31, exact_roundtrips=31)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
