#!/usr/bin/env python3
"""Read-only conditional-domain audit of DSP1/DSP2 given the DSP algorithm selector.

Measures, over the 416 OS 1.01 factory layers, the DSP1 and DSP2 code domains per
algorithm value, whether codes are partitioned by algorithm or shared, and the
direction/purity of the dependency. It attributes no semantics, units or
writability. Detailed output stays local_only.
"""
import argparse
import hashlib
import json
import math
import os
from collections import Counter, defaultdict
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from tools.inspect_sound import catalog_fields, compact_layers  # noqa: E402
from tools.pc1x_discovery.preset_alignment import primary_records  # noqa: E402
from tools import sound_inspection_extended as extension  # noqa: E402

IMAGE_SHA256 = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
PROVENANCE_SHA256 = "58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318"
ALGORITHM = "structure.dsp_algorithm_selector"
DSP1 = "dsp1_function_selector_candidate"
DSP2 = "dsp2_function_selector_candidate"


def load(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise SystemExit(f"input hash mismatch: {path}")
    return raw


def sizes_from(provenance):
    values = json.loads(provenance)["details"]["native_loader"]["initialized_tag_sizes"]
    return {int(key): value for key, value in values.items()}


def layers(image, provenance):
    programs = primary_records(image)
    sizes = sizes_from(provenance)
    rows = []
    for record in programs.values():
        for layer in compact_layers(record, sizes, extended=True):
            rows.append(layer)
    if len(rows) != 416:
        raise SystemExit(f"unexpected layer count: {len(rows)}")
    return rows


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


def domain_per_algorithm(rows, selector):
    domains = defaultdict(Counter)
    for row in rows:
        if ALGORITHM in row and selector in row:
            domains[row[ALGORITHM]][row[selector]] += 1
    result = {}
    for algorithm in sorted(domains):
        counter = domains[algorithm]
        result[str(algorithm)] = {
            "layers": sum(counter.values()),
            "distinct_values": len(counter),
            "values": sorted(counter),
        }
    return result


def shared_values(rows, selector):
    membership = defaultdict(set)
    for row in rows:
        if ALGORITHM in row and selector in row:
            membership[row[selector]].add(row[ALGORITHM])
    return {str(value): sorted(algorithms) for value, algorithms in sorted(membership.items())
            if len(algorithms) > 1}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path,
                        default=Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch" / "C-PC1X-086")
    args = parser.parse_args()
    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    image = load(research / "PC1X-153" / "firmware.bin", IMAGE_SHA256)
    provenance = load(research / "PC1X-064" / "object-provenance-final.json", PROVENANCE_SHA256)

    first = layers(image, provenance)
    second = layers(image, provenance)
    if first != second:
        raise SystemExit("non-deterministic extraction")

    result = {
        "layers": 416,
        "algorithm_values": sorted({row[ALGORITHM] for row in first if ALGORITHM in row}),
        "dsp1_domain_per_algorithm": domain_per_algorithm(first, DSP1),
        "dsp2_domain_per_algorithm": domain_per_algorithm(first, DSP2),
        "dsp1_values_shared_across_algorithms": shared_values(first, DSP1),
        "dsp2_values_shared_across_algorithms": shared_values(first, DSP2),
        "dsp1_to_algorithm": purity(first, DSP1, ALGORITHM),
        "algorithm_to_dsp1": purity(first, ALGORITHM, DSP1),
        "editing_authorized": False,
        "semantics_causality_writability": "UNKNOWN",
    }
    shared1 = result["dsp1_values_shared_across_algorithms"]
    dsp1_domain = {value for row in result["dsp1_domain_per_algorithm"].values() for value in row["values"]}
    result["dsp1_shared_value_count"] = len(shared1)
    result["dsp1_total_value_count"] = len(dsp1_domain)
    if not shared1:
        result["status"] = "GO_DSP1_PARTITIONED_BY_ALGORITHM"
    elif len(shared1) == 1:
        result["status"] = "GO_DSP1_ALMOST_PARTITIONED"
    else:
        result["status"] = "GO_DSP1_SHARED_CODES"
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "conditional_domain.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
