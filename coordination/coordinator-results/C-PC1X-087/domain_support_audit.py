#!/usr/bin/env python3
"""Read-only per-code support and within-algorithm DSP1/DSP2 relation audit.

Refines C-PC1X-086: per DSP algorithm, the layer support of each DSP1/DSP2 code,
well-supported vs isolated codes, and whether DSP1 and DSP2 are linked within the
same algorithm. Attributes no semantics, units or writability; detailed output
stays local_only.
"""
import argparse
import hashlib
import json
import os
from collections import Counter, defaultdict
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from tools.inspect_sound import compact_layers  # noqa: E402
from tools.pc1x_discovery.preset_alignment import primary_records  # noqa: E402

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


def layers(image, provenance):
    programs = primary_records(image)
    sizes = {int(key): value for key, value in
             json.loads(provenance)["details"]["native_loader"]["initialized_tag_sizes"].items()}
    rows = [layer for record in programs.values() for layer in compact_layers(record, sizes, extended=True)]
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


def code_support(rows, algorithm, selector):
    counter = Counter(row[selector] for row in rows if row.get(ALGORITHM) == algorithm and selector in row)
    return {str(code): count for code, count in sorted(counter.items())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path,
                        default=Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch" / "C-PC1X-087")
    args = parser.parse_args()
    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    image = load(research / "PC1X-153" / "firmware.bin", IMAGE_SHA256)
    provenance = load(research / "PC1X-064" / "object-provenance-final.json", PROVENANCE_SHA256)

    first = layers(image, provenance)
    second = layers(image, provenance)
    if first != second:
        raise SystemExit("non-deterministic extraction")

    algorithms = sorted({row[ALGORITHM] for row in first if ALGORITHM in row})
    per_algorithm = {}
    for algorithm in algorithms:
        subset = [row for row in first if row.get(ALGORITHM) == algorithm]
        for selector, name in ((DSP1, "dsp1"), (DSP2, "dsp2")):
            support = code_support(first, algorithm, selector)
            per_algorithm.setdefault(str(algorithm), {})[name] = {
                "layers": len(subset),
                "codes": support,
                "well_supported_ge5": sorted(int(c) for c, n in support.items() if n >= 5),
                "isolated_le2": sorted(int(c) for c, n in support.items() if n <= 2),
            }
        per_algorithm[str(algorithm)]["dsp1_to_dsp2"] = purity(subset, DSP1, DSP2)
        per_algorithm[str(algorithm)]["dsp2_to_dsp1"] = purity(subset, DSP2, DSP1)

    result = {
        "layers": 416,
        "algorithms": algorithms,
        "per_algorithm": per_algorithm,
        "unconditional_dsp1_to_dsp2": purity(first, DSP1, DSP2),
        "unconditional_dsp2_to_dsp1": purity(first, DSP2, DSP1),
        "editing_authorized": False,
        "semantics_causality_writability": "UNKNOWN",
    }
    result["status"] = "GO_DSP1_DOMAIN_SUPPORT"
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "domain_support.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
