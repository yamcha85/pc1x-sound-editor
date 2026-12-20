#!/usr/bin/env python3
"""Read-only variability audit of candidate fields across the OS 1.01 factory corpus.

Aggregates how many layers expose each inspector candidate field and how many
distinct values it takes across the 128 Primary factory Programs. It attributes
no semantics, units or writability. Detailed per-value output stays local_only.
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

from tools.inspect_sound import catalog_fields, compact_layers  # noqa: E402
from tools.pc1x_discovery.preset_alignment import primary_records  # noqa: E402
from tools import sound_inspection_extended as extension  # noqa: E402

IMAGE_SHA256 = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
PROVENANCE_SHA256 = "58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318"
EXPECTED_PROGRAMS = 128
EXPECTED_LAYERS = 416


def load(path, expected):
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected:
        raise SystemExit(f"input hash mismatch: {path}")
    return raw


def sizes_from(provenance):
    values = json.loads(provenance)["details"]["native_loader"]["initialized_tag_sizes"]
    return {int(key): value for key, value in values.items()}


def extract(image, provenance):
    programs = primary_records(image)
    if len(programs) != EXPECTED_PROGRAMS:
        raise SystemExit("unexpected primary Program count")
    sizes = sizes_from(provenance)
    fields = list(catalog_fields(extended=True))
    fields += [field for field in extension.FIELDS if field not in fields]
    stats = {field: Counter() for field in fields}
    layers = 0
    for record in programs.values():
        for layer in compact_layers(record, sizes, extended=True):
            layers += 1
            if not 1 <= layers:
                raise SystemExit("layer accounting failure")
            for field in fields:
                stats[field][layer.get(field)] += 1
    if layers != EXPECTED_LAYERS:
        raise SystemExit(f"unexpected layer count: {layers}")
    return stats


def domain_class(distinct):
    # Purely a distinct-value count bucket; it attributes no semantics or units.
    if distinct <= 4:
        return "tiny"
    if distinct <= 16:
        return "small"
    if distinct <= 64:
        return "medium"
    return "broad"


def summarize(stats):
    summary = {}
    for field, counter in stats.items():
        present = {value: count for value, count in counter.items() if value is not None}
        absent = counter.get(None, 0)
        values = sorted(present)
        summary[field] = {
            "present": sum(present.values()),
            "absent": absent,
            "distinct_values": len(present),
            "min": values[0] if values else None,
            "max": values[-1] if values else None,
            "domain_class": domain_class(len(present)),
            "values": values if len(values) <= 32 else "many",
        }
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path,
                        default=Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch" / "C-PC1X-084")
    args = parser.parse_args()
    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    image = load(research / "PC1X-153" / "firmware.bin", IMAGE_SHA256)
    provenance = load(research / "PC1X-064" / "object-provenance-final.json", PROVENANCE_SHA256)

    first = extract(image, provenance)
    second = extract(image, provenance)
    if first != second:
        raise SystemExit("non-deterministic extraction")

    summary = summarize(first)
    varying = sorted(f for f, row in summary.items() if row["distinct_values"] > 1)
    constant = sorted(f for f, row in summary.items()
                      if row["distinct_values"] == 1 and row["present"] > 0)
    always_absent = sorted(f for f, row in summary.items() if row["present"] == 0)

    result = {
        "status": "GO_STRUCTURAL_VARIABILITY" if varying else "NO_GO_NO_VARIATION",
        "programs": EXPECTED_PROGRAMS,
        "layers": EXPECTED_LAYERS,
        "field_count": len(summary),
        "varying_fields": varying,
        "constant_fields": constant,
        "always_absent_fields": always_absent,
        "per_field": summary,
        "editing_authorized": False,
        "semantics_units_writability": "UNKNOWN",
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "variability.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
