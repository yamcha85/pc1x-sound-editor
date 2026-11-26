"""Replay the bounded PC3 Liquid T Lead geometry audit and emit aggregates."""

import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct
from zipfile import BadZipFile, ZipFile


ARCHIVE_SHA256 = "7f3c7aed57e893a7f6f00781ac16149db01b88aa9568621a7234038687b6a895"
MEMBERS = {
    "LIQUIDT.PC3": (8816, "b6d67466c0a1c9fa2059f110e114189dd830be400c768d8068b7ad59e058ef44"),
    "LiquidT.pdf": (37952, "8807c2b28ce6a8320ca0733cbfc48fc5b4e713221f776574772457c22f667907"),
}
FIRST_RECORD = 36
RECORD_HEADER = struct.Struct(">5I")
PROGRAM_FAMILY = 138
FIRST_LAYER_ANCHOR = 260
TAIL_TAG = b"LayerRFU"


def records(image):
    """Walk native record lengths rather than search for printable names."""
    if len(image) < FIRST_RECORD + 4 or image[:4] != b"COOL":
        raise ValueError("missing benchmark container header")
    declared = int.from_bytes(image[8:12], "big")
    span = int.from_bytes(image[32:36], "big", signed=True)
    if declared != len(image) or FIRST_RECORD - span != declared or image[-4:] != bytes(4):
        raise ValueError("container size, signed chunk or terminator mismatch")
    limit = declared - 4
    cursor = FIRST_RECORD
    found = []
    while cursor < limit:
        if cursor + RECORD_HEADER.size > limit:
            raise ValueError("truncated record header")
        family, _, _, size, name_size = RECORD_HEADER.unpack_from(image, cursor)
        end = cursor + size
        if not (0 < name_size < size - RECORD_HEADER.size and end <= limit):
            raise ValueError("record or name span out of bounds")
        found.append((family, image[cursor:end]))
        cursor = end
    return found


def layer_starts(program, anchor):
    # Use class and fixed short header components only. The candidate range,
    # variant byte, expected count, stride and footer marker play no part here.
    return [offset for offset in range(RECORD_HEADER.size, len(program) - 9)
            if program[offset:offset + 2] == anchor[:2]
            and program[offset + 4:offset + 6] == anchor[4:6]
            and program[offset + 7:offset + 10] == anchor[7:10]]


def layer_geometry(program, anchor):
    starts = layer_starts(program, anchor)
    strides = {b - a for a, b in zip(starts, starts[1:])}
    if len(strides) != 1:
        raise ValueError("candidate layer headers do not establish one stride")
    stride = strides.pop()
    ends = [offset + stride for offset in starts]
    if stride < 318 or ends[-1] > len(program) - 4:
        raise ValueError("predicted layer ends exceed benchmark bounds")
    # Cross-check every predicted footer independently of the start scan.
    footers = [end for end in range(len(TAIL_TAG), len(program) + 1)
               if program[end - len(TAIL_TAG):end] == TAIL_TAG]
    if ends != footers:
        raise ValueError("header-derived boundaries disagree with footer markers")
    return stride, [program[a:b] for a, b in zip(starts, ends, strict=True)]


def source_label(layer):
    # An ASCII label near the footer is a clue about an oscillator or sample,
    # without proving its native keymap ID, routing or audible contribution.
    return layer[290:310].split(b"\0", 1)[0].strip().lower()


def source_family(label):
    for term, family in ((b"partial", "harmonic_partials"), (b"square", "square"), (b"saw", "saw"),
                         (b"sine", "sine"), (b"guitar", "guitar_label"), (b"piano", "piano_label")):
        if term in label:
            return family
    return "unclassified"


def audit_payload(image):
    all_records = records(image)
    programs = [record for family, record in all_records if family == PROGRAM_FAMILY]
    companions = [record for family, record in all_records if family != PROGRAM_FAMILY]
    if len(programs) != 2:
        raise ValueError("expected two benchmark Program records")
    anchor = programs[0][FIRST_LAYER_ANCHOR:FIRST_LAYER_ANCHOR + 10]
    if len(anchor) != 10:
        raise ValueError("missing first Program header anchor")
    rows = [layer_geometry(program, anchor) for program in programs]
    stride, baseline = rows[0]
    if rows[1][0] != stride or len(rows[1][1]) != len(baseline):
        raise ValueError("variant has different layer geometry")
    wrong = bytes([anchor[0] ^ 255]) + anchor[1:]
    first_labels, second_labels = ([source_label(layer) for layer in layers] for _, layers in rows)
    families = [source_family(label) for label in first_labels]
    bounds = Counter(layer[2:4] for layer in baseline)
    piano_bounds = sorted(layer[2:4] for layer, kind in zip(baseline, families, strict=True)
                          if kind == "piano_label")
    adjacent = len(piano_bounds) == 2 and piano_bounds[0][1] + 1 == piano_bounds[1][0]
    return dict(
        schema_version="pc1x-liquid-t-benchmark/1",
        bounded_container_objects=len(all_records),
        program_records=len(programs),
        companion_records=len(companions),
        record_bytes_by_variant=[len(program) for program in programs],
        layer_headers_by_variant=[len(layers) for _, layers in rows],
        predicted_layer_footers_matched=sum(len(layers) for _, layers in rows),
        layer_stride_bytes=stride,
        control_companion_header_matches=sum(len(layer_starts(record, anchor)) for record in companions),
        control_corrupted_signature_matches=sum(len(layer_starts(record, wrong)) for record in programs),
        distinct_source_labels_per_variant=[len(set(first_labels)), len(set(second_labels))],
        source_label_families_per_variant=dict(sorted(Counter(families).items())),
        same_source_label_order=first_labels == second_labels,
        candidate_header_range_group_sizes=sorted(bounds.values(), reverse=True),
        adjacent_piano_label_header_pairs=adjacent,
        verified_layer_activation=0,
        verified_pc1x_parameter_interpretations=0,
        writable_fields=0,
    )


def audit_archive(path):
    data = path.read_bytes()
    if sha256(data).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("archive SHA-256 does not match the benchmark")
    with ZipFile(BytesIO(data)) as archive:
        entries = archive.infolist()
        if len(entries) != len(MEMBERS) or {item.filename for item in entries} != MEMBERS.keys():
            raise ValueError("unexpected ZIP members")
        verified = {}
        for item in entries:
            size, digest = MEMBERS[item.filename]
            if item.file_size != size:
                raise ValueError("ZIP member length mismatch")
            payload = archive.read(item)
            if sha256(payload).hexdigest() != digest:
                raise ValueError("ZIP member SHA-256 mismatch")
            verified[item.filename] = payload
    return audit_payload(verified["LIQUIDT.PC3"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        result = audit_archive(args.archive)
    except (ValueError, OSError, BadZipFile) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
