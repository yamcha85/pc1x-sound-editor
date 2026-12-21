#!/usr/bin/env python3
"""Reproduce the bounded raw-coordinate audit for the 17 envelope candidates.

The script prints only pinned hashes, structural counts, and field coordinates.
Firmware records, field values, and provenance details stay in local memory.
"""
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from tools.pc1x_discovery.pc1x_memory_edges import verify_provenance  # noqa: E402
from tools.pc1x_discovery.pc1x_rom_loader import walk_program_tags  # noqa: E402
from tools.pc1x_discovery.preset_alignment import primary_records  # noqa: E402
from tools import sound_inspection_extended as extension  # noqa: E402

OS101_SHA256 = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
OS202_SHA256 = "36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
PROVENANCE_SHA256 = "58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318"
EXPECTED = {
    "ampenv_natural_flag_candidate": (0x20, 2, 72),
    "env_control_attack_adjust_candidate": (0x20, 3, 73),
    "env_control_release_adjust_candidate": (0x20, 12, 82),
    "ampenv_loop_selector_and_count_candidate": (0x21, 1, 103),
    "ampenv_attack1_level_candidate": (0x21, 2, 104),
    "ampenv_attack1_segment_time_candidate": (0x21, 3, 105),
    "ampenv_attack2_level_candidate": (0x21, 4, 106),
    "ampenv_attack2_segment_time_candidate": (0x21, 5, 107),
    "ampenv_attack3_level_candidate": (0x21, 6, 108),
    "ampenv_attack3_segment_time_candidate": (0x21, 7, 109),
    "ampenv_decay3_level_candidate": (0x21, 8, 110),
    "ampenv_decay3_segment_time_candidate": (0x21, 9, 111),
    "ampenv_release1_level_candidate": (0x21, 10, 112),
    "ampenv_release1_segment_time_candidate": (0x21, 11, 113),
    "ampenv_release2_level_candidate": (0x21, 12, 114),
    "ampenv_release2_segment_time_candidate": (0x21, 13, 115),
    "ampenv_release3_segment_time_candidate": (0x21, 15, 117),
}
ATLAS_PATH = ROOT / "schemas" / "pc1x-layer-field-atlas-v0.14.json"


def load_pinned(path, expected, maximum):
    raw = path.read_bytes()
    if len(raw) > maximum or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"pinned input mismatch: {path.name}")
    return raw


def check_atlas():
    atlas = json.loads(ATLAS_PATH.read_text(encoding="utf-8"))
    fields = {row["id"]: row for row in atlas.get("fields", [])}
    if len(fields) != 56 or set(EXPECTED) != extension.ENVELOPE_FIELD_IDS:
        raise ValueError("atlas inventory or envelope candidate set changed")
    for field_id, (tag, offset, absolute) in EXPECTED.items():
        field = extension.FIELDS[field_id]
        row = fields.get(field_id)
        if (
            row is None
            or field.tag != tag
            or field.offset != offset
            or extension.ENVELOPE_BLOCKS.get(tag) != ({0x20: 70, 0x21: 102}[tag], 16)
            or (row.get("relative_offset"), row.get("width_bytes")) != (absolute, 1)
            or absolute != extension.ENVELOPE_BLOCKS[tag][0] + offset
        ):
            raise ValueError(f"atlas coordinate disagreement: {field_id}")
    return fields


def audit_layers(records, sizes, fields):
    if sizes.get(0x20) != 16 or sizes.get(0x21) != 16:
        raise ValueError("tag 0x20/0x21 registered size is not 16 bytes")

    layer_count = 0
    unique_bounded = {0x20: 0, 0x21: 0}
    coverage = dict.fromkeys(fields, 0)
    for record in records.values():
        payload = 4 + int.from_bytes(record[4:6], "big")
        tags, terminator = walk_program_tags(record, payload, sizes)
        if terminator is None or len(record) - terminator not in (1, 2):
            raise ValueError("compact Program tag chain is incomplete")
        starts = [position for position, tag in tags if tag == 0x09]
        if not 1 <= len(starts) <= 4:
            raise ValueError("invalid compact layer count")
        for begin, end in zip(starts, (*starts[1:], terminator), strict=True):
            layer_count += 1
            sections = [(position, tag) for position, tag in tags if begin <= position < end]
            positions = {
                tag: [position for position, actual in sections if actual == tag]
                for tag in (0x20, 0x21)
            }
            for tag in (0x20, 0x21):
                found = positions[tag]
                if len(found) != 1:
                    raise ValueError(f"tag 0x{tag:02X} absent or duplicated in a layer")
                start = found[0]
                size = sizes[tag]
                if (
                    record[start] != tag
                    or start + size > end
                    or len(record[start:start + size]) != size
                ):
                    raise ValueError(f"tag 0x{tag:02X} exceeds its layer bounds")
                unique_bounded[tag] += 1
            for field_id, (tag, offset, _absolute) in EXPECTED.items():
                start = positions[tag][0]
                size = sizes[tag]
                if offset + 1 > size or start + offset + 1 > end:
                    raise ValueError(f"field exceeds tag/layer bounds: {field_id}")
                coverage[field_id] += 1

    if layer_count != 416 or unique_bounded != {0x20: 416, 0x21: 416}:
        raise ValueError("unexpected layer or tag coverage")
    if set(coverage.values()) != {416}:
        raise ValueError("one or more candidate coordinates are not present in every layer")
    return layer_count, unique_bounded, coverage


def main():
    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    image101 = load_pinned(research / "PC1X-153" / "firmware.bin", OS101_SHA256, 2_000_000)
    image202 = load_pinned(research / "PC1X-063" / "firmware.bin", OS202_SHA256, 2_200_000)
    provenance_raw = load_pinned(
        research / "PC1X-064" / "object-provenance-final.json", PROVENANCE_SHA256, 400_000
    )
    provenance = verify_provenance(provenance_raw)
    sizes = {
        int(tag): width
        for tag, width in provenance["details"]["native_loader"]["initialized_tag_sizes"].items()
    }

    atlas = check_atlas()
    records101 = primary_records(image101)
    records202 = primary_records(image202)
    if set(records101) != set(records202) or len(records101) != 128:
        raise ValueError("Primary record inventories differ")
    identical = sum(records101[name] == records202[name] for name in records101)
    if identical != 128:
        raise ValueError("Primary records are not byte-identical")

    layers, tag_coverage, field_coverage = audit_layers(records101, sizes, EXPECTED)
    result = {
        "status": "PASS_RAW_POSITIONAL_MAPPING_ONLY",
        "pins": {
            "os101_sha256": OS101_SHA256,
            "os202_sha256": OS202_SHA256,
            "provenance_sha256": PROVENANCE_SHA256,
        },
        "primary_records": {"count": 128, "byte_identical": identical},
        "layers_os101": layers,
        "tag_payload_bytes": {"0x20": sizes[0x20], "0x21": sizes[0x21]},
        "tag_unique_bounded_layers": {
            f"0x{tag:02X}": count for tag, count in sorted(tag_coverage.items())
        },
        "fields": {
            field_id: {
                "tag": f"0x{tag:02X}",
                "tag_offset": offset,
                "atlas_expanded_offset": absolute,
                "width_bytes": 1,
                "layers_present": field_coverage[field_id],
            }
            for field_id, (tag, offset, absolute) in EXPECTED.items()
        },
        "interpretation": "raw coordinates only; runtime semantics, units, legal values and writability UNKNOWN",
        "editing_authorized": False,
    }
    if len(atlas) != 56:
        raise AssertionError("unreachable atlas check")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
