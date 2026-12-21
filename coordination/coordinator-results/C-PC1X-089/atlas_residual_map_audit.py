#!/usr/bin/env python3
"""Audit two structural anchors for previously unmapped atlas candidates.

The audit tests a direct layer-header byte and a second 8-byte native tag
adjacent to the already anchored 0x14 segment. It deliberately does not infer
parameter meaning, units, runtime behavior, or writability. Raw detail remains
local_only.
"""
import argparse
import hashlib
import json
import os
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from tools.pc1x_discovery.preset_alignment import primary_records  # noqa: E402
from tools.pc1x_discovery.pc1x_rom_loader import walk_program_tags  # noqa: E402
from tools import sound_inspection_extended as extension  # noqa: E402

IMAGE_SHA256 = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
PROVENANCE_SHA256 = "58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318"
ATLAS = ROOT / "schemas" / "pc1x-layer-field-atlas-v0.14.json"
KNOWN_NATIVE = {0x14: (46, 8), 0x18: (38, 4)}
LFO2_FIELDS = {
    "lfo2_rate_control_candidate": 56,
    "lfo2_min_rate_candidate": 57,
    "lfo2_max_rate_candidate": 58,
    "lfo2_phase_candidate": 59,
    "lfo2_shape_candidate": 60,
}
HEADER_FIELD = "stereo_enable_mask_candidate"


def header_field_offset(tag, size):
    if tag != 0x09 or size != 16 or not 0 <= 7 < size:
        raise ValueError("invalid layer-header mapping")
    return 7


def lfo2_tag_offsets(positions14, positions15, sizes, layer_end):
    if sizes.get(0x14) != 8 or sizes.get(0x15) != 8:
        raise ValueError("invalid native-tag sizes")
    if len(positions14) != 1 or len(positions15) != 1:
        raise ValueError("native-tag anchor is absent or ambiguous")
    start14, start15 = positions14[0], positions15[0]
    if start15 != start14 + sizes[0x14] or start15 + sizes[0x15] > layer_end:
        raise ValueError("native-tag adjacency or layer bounds failed")
    expanded_start15 = KNOWN_NATIVE[0x14][0] + sizes[0x14]
    return {
        field_id: relative - expanded_start15
        for field_id, relative in LFO2_FIELDS.items()
    }


def load_pinned(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise SystemExit(f"input hash mismatch: {path}")
    return raw


def prior_mapping(field):
    relative, width = field["relative_offset"], field["width_bytes"]
    for tag, (start, size) in extension.BLOCKS.items():
        if start <= relative and relative + width <= start + size:
            return tag, relative - start, width
    for tag, (start, size) in KNOWN_NATIVE.items():
        if start <= relative and relative + width <= start + size:
            return tag, relative - start, width
    return None


def check_synthetic_guards():
    """Negative/positive arithmetic checks independent of firmware input."""
    def rejected(call):
        try:
            call()
        except ValueError:
            return
        raise AssertionError("invalid synthetic mapping was accepted")

    assert header_field_offset(0x09, 16) == 7
    rejected(lambda: header_field_offset(0x09, 7))
    rejected(lambda: header_field_offset(0x08, 16))
    sizes = {0x14: 8, 0x15: 8}
    offsets = lfo2_tag_offsets([100], [108], sizes, 200)
    assert offsets == {
        field_id: relative - 54 for field_id, relative in LFO2_FIELDS.items()
    }
    rejected(lambda: lfo2_tag_offsets([100], [107], sizes, 200))
    rejected(lambda: lfo2_tag_offsets([100, 120], [108], sizes, 200))
    rejected(lambda: lfo2_tag_offsets([100], [108], {0x14: 8, 0x15: 7}, 200))
    rejected(lambda: lfo2_tag_offsets([100], [108], sizes, 115))


def layer_rows(image, provenance, fields):
    sizes = {
        int(key): value
        for key, value in json.loads(provenance)["details"]["native_loader"]
        ["initialized_tag_sizes"].items()
    }
    if sizes.get(0x09) != 16 or sizes.get(0x14) != 8 or sizes.get(0x15) != 8:
        raise SystemExit("pinned tag-size prerequisites failed")

    programs = primary_records(image)
    rows = []
    tag_counts = Counter()
    distances = Counter()
    all_layer_tags = Counter()
    for record in programs.values():
        tags, terminator = walk_program_tags(
            record, 4 + int.from_bytes(record[4:6], "big"), sizes
        )
        if terminator is None:
            raise SystemExit("incomplete compact Program tag chain")
        starts = [position for position, tag in tags if tag == 9]
        if not 1 <= len(starts) <= 4:
            raise SystemExit("invalid layer marker count")
        for begin, end in zip(starts, (*starts[1:], terminator), strict=True):
            sections = [(position, tag) for position, tag in tags if begin <= position < end]
            by_tag = {}
            for position, tag in sections:
                by_tag.setdefault(tag, []).append(position)
                all_layer_tags[tag] += 1
            tag_counts["layers"] += 1
            tag_counts["header09_unique"] += len(by_tag.get(0x09, [])) == 1
            tag_counts["header09_field_bounded"] += (
                len(by_tag.get(0x09, [])) == 1
                and by_tag[0x09][0] + 7 < by_tag[0x09][0] + sizes[0x09]
            )
            has14 = len(by_tag.get(0x14, [])) == 1
            has15 = len(by_tag.get(0x15, [])) == 1
            if has14 and has15:
                distances[by_tag[0x15][0] - by_tag[0x14][0]] += 1
                tag_counts["14_15_unique_pair"] += 1
                try:
                    lfo2_tag_offsets(
                        by_tag.get(0x14, []), by_tag.get(0x15, []), sizes, end
                    )
                except ValueError:
                    pass
                else:
                    tag_counts["15_at_14_plus_8"] += 1
            elif len(by_tag.get(0x14, [])) > 1 or len(by_tag.get(0x15, [])) > 1:
                raise SystemExit("ambiguous repeated 0x14/0x15 within a layer")

            values = {}
            for field_id, (tag, offset, width) in fields.items():
                positions = by_tag.get(tag, [])
                if len(positions) > 1:
                    raise SystemExit(f"ambiguous tag 0x{tag:02X}")
                if positions and offset + width <= sizes[tag]:
                    position = positions[0] + offset
                    if position + width > end:
                        raise SystemExit("mapped field exceeds its layer boundary")
                    values[field_id] = int.from_bytes(
                        record[position:position + width], "big"
                    )
            rows.append(values)

    if len(rows) != 416:
        raise SystemExit(f"unexpected layer count: {len(rows)}")
    if tag_counts["header09_unique"] != 416 or tag_counts["header09_field_bounded"] != 416:
        raise SystemExit("layer-header anchor is incomplete")
    if tag_counts["14_15_unique_pair"] != all_layer_tags[0x15]:
        raise SystemExit("0x15 has no unique 0x14 anchor in a layer")
    if tag_counts["15_at_14_plus_8"] != tag_counts["14_15_unique_pair"]:
        raise SystemExit("0x15 does not immediately follow 0x14")
    if sum(distances.values()) and set(distances) != {8}:
        raise SystemExit("unexpected 0x14/0x15 compact spacing")
    return rows, sizes, tag_counts, all_layer_tags, distances


def summarize(values):
    counter = Counter(values)
    present = [value for value in values if value is not None]
    distinct = sorted(set(present))
    return {
        "present": len(present),
        "absent": len(values) - len(present),
        "distinct_values": len(distinct),
        "min": distinct[0] if distinct else None,
        "max": distinct[-1] if distinct else None,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch" / "C-PC1X-089",
    )
    args = parser.parse_args()
    check_synthetic_guards()

    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    image = load_pinned(
        research / "PC1X-153" / "firmware.bin", IMAGE_SHA256
    )
    provenance = load_pinned(
        research / "PC1X-064" / "object-provenance-final.json", PROVENANCE_SHA256
    )
    atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
    if len(atlas["fields"]) != 56 or len({row["id"] for row in atlas["fields"]}) != 56:
        raise SystemExit("unexpected atlas field inventory")

    fields = {row["id"]: row for row in atlas["fields"]}
    prior = {
        field_id: mapped
        for field_id, field in fields.items()
        if (mapped := prior_mapping(field)) is not None
    }
    if len(prior) != 33:
        raise SystemExit(f"unexpected prior mapping count: {len(prior)}")
    if HEADER_FIELD not in fields or fields[HEADER_FIELD]["relative_offset"] != 7:
        raise SystemExit("unexpected layer-header candidate")
    if set(LFO2_FIELDS) - fields.keys() or any(
        fields[field_id]["relative_offset"] != offset
        for field_id, offset in LFO2_FIELDS.items()
    ):
        raise SystemExit("unexpected LFO2 candidate offsets")

    added = {HEADER_FIELD: (0x09, header_field_offset(0x09, 16), 1)}
    lfo2_offsets = lfo2_tag_offsets([0], [8], {0x14: 8, 0x15: 8}, 16)
    added.update({
        field_id: (0x15, offset, 1)
        for field_id, offset in lfo2_offsets.items()
    })
    mapping = {**prior, **added}
    if len(mapping) != 39 or len(set(mapping) & set(prior)) != 33:
        raise SystemExit("overlapping or incomplete mapping inventory")

    first = layer_rows(image, provenance, mapping)
    second = layer_rows(image, provenance, mapping)
    if first[0] != second[0] or first[2:] != second[2:]:
        raise SystemExit("non-deterministic structural extraction")
    rows, sizes, tag_counts, all_layer_tags, distances = first

    variability = {
        field_id: summarize([row.get(field_id) for row in rows])
        for field_id in added
    }
    unmapped = sorted(set(fields) - set(mapping))
    expected_unmapped = sorted(
        field_id
        for field_id in fields
        if field_id.startswith("ampenv_") or field_id.startswith("env_control_")
    )
    if unmapped != expected_unmapped or len(unmapped) != 17:
        raise SystemExit("unexpected residual mapping gap")

    result = {
        "status": "GO_SCOPED_RESIDUAL_MAPS",
        "atlas_fields": len(fields),
        "previously_mapped": len(prior),
        "newly_mapped": len(added),
        "now_mapped": len(mapping),
        "still_unmapped": len(unmapped),
        "unmapped_fields": unmapped,
        "new_mapping": {
            HEADER_FIELD: {"tag": "0x09", "tag_relative_offset": 7, "width_bytes": 1},
            **{
                field_id: {
                    "tag": "0x15",
                    "tag_relative_offset": lfo2_offsets[field_id],
                    "width_bytes": 1,
                }
                for field_id, relative in LFO2_FIELDS.items()
            },
        },
        "tag_structure": {
            "registered_size_09": sizes[0x09],
            "registered_size_14": sizes[0x14],
            "registered_size_15": sizes[0x15],
            "layers": tag_counts["layers"],
            "layer_header09_unique_and_bounded": tag_counts["header09_field_bounded"],
            "layers_with_unique_14_and_15": tag_counts["14_15_unique_pair"],
            "layers_with_15_at_14_plus_8": tag_counts["15_at_14_plus_8"],
            "tag15_layer_occurrences": all_layer_tags[0x15],
            "tag15_minus_tag14_distance_counts": {
                str(distance): count for distance, count in sorted(distances.items())
            },
        },
        "new_field_variability": variability,
        "editing_authorized": False,
        "semantics_units_causality_writability": "UNKNOWN",
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "residual_maps.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        key: result[key]
        for key in (
            "status", "atlas_fields", "previously_mapped", "newly_mapped",
            "now_mapped", "still_unmapped", "unmapped_fields",
            "tag_structure", "new_field_variability",
        )
    }, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
