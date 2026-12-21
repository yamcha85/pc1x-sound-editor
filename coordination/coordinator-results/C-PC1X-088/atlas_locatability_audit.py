#!/usr/bin/env python3
"""Read-only locatability, variability and co-variation audit of the 56 atlas fields.

Maps each atlas field to the compact factory geometry using only the declared
tag/block regions (sound_inspection_extended.BLOCKS and inspect_sound.NATIVE_FIELDS),
measures variability across the 416 OS 1.01 factory layers for the locatable
fields, and reports co-variation for them. Non-locatable fields stay a declared
mapping gap. No semantics, units or writability; detailed output stays local_only.
"""
import argparse
import hashlib
import json
import os
from collections import Counter, defaultdict
from itertools import combinations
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
NATIVE = {0x14: (46, 8), 0x18: (38, 4)}  # declared expanded start and tag length


def load(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise SystemExit(f"input hash mismatch: {path}")
    return raw


def field_map(field):
    rel, width = field["relative_offset"], field["width_bytes"]
    for tag, (start, size) in extension.BLOCKS.items():
        if start <= rel and rel + width <= start + size:
            return tag, rel - start, width
    for tag, (start, length) in NATIVE.items():
        if start <= rel and rel + width <= start + length:
            return tag, rel - start, width
    return None


def layers(image, provenance, mapping):
    programs = primary_records(image)
    sizes = {int(key): value for key, value in
             json.loads(provenance)["details"]["native_loader"]["initialized_tag_sizes"].items()}
    rows = []
    for record in programs.values():
        tags, terminator = walk_program_tags(record, 4 + int.from_bytes(record[4:6], "big"), sizes)
        starts = [pos for pos, tag in tags if tag == 9]
        for begin, end in zip(starts, (*starts[1:], terminator), strict=True):
            sections = [(pos, tag) for pos, tag in tags if begin <= pos < end]
            blocks = extension.compact_blocks(record, end, sections, sizes)
            native_pos = {}
            for pos, tag in sections:
                if tag in NATIVE:
                    native_pos.setdefault(tag, pos)
            values = {}
            for field_id, (tag, offset, width) in mapping.items():
                if tag in extension.BLOCKS:
                    block = blocks.get(tag)
                    if block and offset + width <= len(block):
                        values[field_id] = int.from_bytes(block[offset:offset + width], "big")
                elif tag in native_pos:
                    pos = native_pos[tag] + offset
                    if pos + width <= len(record):
                        values[field_id] = int.from_bytes(record[pos:pos + width], "big")
            rows.append(values)
    if len(rows) != 416:
        raise SystemExit(f"unexpected layer count: {len(rows)}")
    return rows


def domain_class(distinct):
    return "tiny" if distinct <= 4 else "small" if distinct <= 16 else "medium" if distinct <= 64 else "broad"


def purity(rows, source, target):
    by_source = defaultdict(Counter)
    for row in rows:
        if source in row and target in row:
            by_source[row[source]][row[target]] += 1
    total = sum(sum(inner.values()) for inner in by_source.values())
    if total == 0:
        return None
    value = sum((sum(inner.values()) / total) * (max(inner.values()) / sum(inner.values()))
                for inner in by_source.values())
    support = [sum(inner.values()) for inner in by_source.values()]
    return {"purity": round(value, 4), "layers": total,
            "source_distinct_values": len(support), "source_min_support": min(support)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path,
                        default=Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch" / "C-PC1X-088")
    args = parser.parse_args()
    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    image = load(research / "PC1X-153" / "firmware.bin", IMAGE_SHA256)
    provenance = load(research / "PC1X-064" / "object-provenance-final.json", PROVENANCE_SHA256)
    atlas = json.loads(ATLAS.read_text(encoding="utf-8"))

    mapping, unmapped = {}, []
    for field in atlas["fields"]:
        located = field_map(field)
        if located is None:
            unmapped.append(field["id"])
        else:
            mapping[field["id"]] = located

    first = layers(image, provenance, mapping)
    second = layers(image, provenance, mapping)
    if first != second:
        raise SystemExit("non-deterministic extraction")

    variability = {}
    for field_id in mapping:
        counter = Counter(row.get(field_id) for row in first)
        present = {value: count for value, count in counter.items() if value is not None}
        values = sorted(present)
        variability[field_id] = {
            "present": sum(present.values()), "absent": counter.get(None, 0),
            "distinct_values": len(present), "min": values[0] if values else None,
            "max": values[-1] if values else None, "domain_class": domain_class(len(present)),
        }

    ids = sorted(mapping)
    directed = []
    for a, b in combinations(ids, 2):
        for source, target in ((a, b), (b, a)):
            stats = purity(first, source, target)
            if not stats:
                continue
            directed.append({"source": source, "target": target, "conditional_purity": stats["purity"],
                             "layers": stats["layers"], "source_distinct_values": stats["source_distinct_values"],
                             "source_min_support": stats["source_min_support"]})
    directed.sort(key=lambda row: -row["conditional_purity"])
    reliable = lambda row: row["source_distinct_values"] <= 32 and row["source_min_support"] >= 3
    strong = [row for row in directed if row["conditional_purity"] >= 0.99 and reliable(row)]

    result = {
        "status": "GO_ATLAS_COMPACT_LOCATABILITY",
        "atlas_fields": len(atlas["fields"]),
        "locatable_fields": len(mapping),
        "unmapped_fields": sorted(unmapped),
        "variability": variability,
        "varying_fields": sorted(f for f, row in variability.items() if row["distinct_values"] > 1),
        "constant_fields": sorted(f for f, row in variability.items() if row["distinct_values"] == 1),
        "strong_covariation_pairs": strong,
        "reliable_top_pairs": [row for row in directed if reliable(row)][:15],
        "editing_authorized": False,
        "semantics_causality_writability": "UNKNOWN",
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "locatability.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in
                      ("status", "atlas_fields", "locatable_fields", "unmapped_fields",
                       "varying_fields", "constant_fields")}, ensure_ascii=False, indent=2, sort_keys=True))
    print("strong_covariation_pairs:", json.dumps(strong, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
