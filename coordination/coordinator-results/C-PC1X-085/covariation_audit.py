#!/usr/bin/env python3
"""Read-only co-variation audit of candidate fields across the OS 1.01 factory corpus.

Computes the observed mutual information (bits) between every pair of the 18
inspector candidate fields over the 416 factory layers, plus a deterministic
"one field determines the other" flag. It attributes no semantics, causality,
units or writability. Detailed output stays local_only.
"""
import argparse
import hashlib
import json
import math
import os
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from tools.inspect_sound import catalog_fields, compact_layers  # noqa: E402
from tools.pc1x_discovery.preset_alignment import primary_records  # noqa: E402
from tools import sound_inspection_extended as extension  # noqa: E402

IMAGE_SHA256 = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
PROVENANCE_SHA256 = "58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318"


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
    fields = list(catalog_fields(extended=True))
    fields += [field for field in extension.FIELDS if field not in fields]
    rows = []
    for record in programs.values():
        for layer in compact_layers(record, sizes, extended=True):
            rows.append({field: layer[field] for field in fields if field in layer})
    if len(rows) != 416:
        raise SystemExit(f"unexpected layer count: {len(rows)}")
    return rows


def entropy(counter, total):
    return -sum((count / total) * math.log2(count / total) for count in counter.values())


def mutual_information(rows, a, b):
    pairs = Counter((row[a], row[b]) for row in rows if a in row and b in row)
    total = sum(pairs.values())
    if total == 0:
        return total, 0.0, 0.0, False
    pa = Counter()
    pb = Counter()
    for (va, vb), count in pairs.items():
        pa[va] += count
        pb[vb] += count
    ha, hb, hab = entropy(pa, total), entropy(pb, total), entropy(pairs, total)
    mi = max(ha + hb - hab, 0.0)
    # Conditional purity P(a) * max_b P(b|a): robust to high-cardinality fields,
    # unlike raw MI which inflates with many categories and few samples.
    by_a = defaultdict(Counter)
    for (va, vb), count in pairs.items():
        by_a[va][vb] += count
    purity = sum((sum(inner.values()) / total) * (max(inner.values()) / sum(inner.values()))
                 for inner in by_a.values())
    denominator = min(ha, hb)
    normalized = mi / denominator if denominator > 0 else 0.0
    a_determines_b = all(len(inner) == 1 for inner in by_a.values())
    support = [sum(inner.values()) for inner in by_a.values()]
    return {"layers": total, "mutual_information_bits": mi, "conditional_purity": purity,
            "normalized_mutual_information": normalized, "source_determines_target": a_determines_b,
            "source_distinct_values": len(support), "source_min_support": min(support),
            "source_median_support": sorted(support)[len(support) // 2]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path,
                        default=Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch" / "C-PC1X-085")
    args = parser.parse_args()
    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    image = load(research / "PC1X-153" / "firmware.bin", IMAGE_SHA256)
    provenance = load(research / "PC1X-064" / "object-provenance-final.json", PROVENANCE_SHA256)

    first = layers(image, provenance)
    second = layers(image, provenance)
    if first != second:
        raise SystemExit("non-deterministic extraction")

    fields = sorted({key for row in first for key in row})
    directed = []
    for a, b in combinations(fields, 2):
        for source, target in ((a, b), (b, a)):
            stats = mutual_information(first, source, target)
            if stats["layers"] == 0:
                continue
            directed.append({"source": source, "target": target,
                             "layers": stats["layers"],
                             "conditional_purity": round(stats["conditional_purity"], 4),
                             "normalized_mutual_information": round(stats["normalized_mutual_information"], 4),
                             "mutual_information_bits": round(stats["mutual_information_bits"], 4),
                             "source_determines_target": stats["source_determines_target"],
                             "source_distinct_values": stats["source_distinct_values"],
                             "source_min_support": stats["source_min_support"],
                             "source_median_support": stats["source_median_support"]})
    directed.sort(key=lambda row: (-row["conditional_purity"], -row["normalized_mutual_information"]))
    # Purity alone is inflated by low-support sources (e.g. the 143-value keymap):
    # require a bounded source domain and at least a few observations per value.
    reliable = lambda row: row["source_distinct_values"] <= 32 and row["source_min_support"] >= 3
    strong = [row for row in directed
              if row["conditional_purity"] >= 0.99 and reliable(row)]
    high_support_top = [row for row in directed if reliable(row)][:15]

    result = {
        "status": "GO_STRUCTURAL_COVARIATION" if strong else "NO_GO_NO_STRONG_DEPENDENCE",
        "layers": 416,
        "fields": len(fields),
        "directed_pairs": len(directed),
        "strong_purity_pairs_ge_0_99_with_support": strong,
        "reliable_top_pairs": high_support_top,
        "caution": "High-cardinality sources inflate purity; only low-support-filtered pairs are reported as strong.",
        "editing_authorized": False,
        "semantics_causality_writability": "UNKNOWN",
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "covariation.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
