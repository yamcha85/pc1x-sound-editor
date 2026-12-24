"""Read-only advisory against the 416-layer OS 1.01 factory corpus.

Marginal counts are from C-PC1X-086/087. Joint observations are bounded,
not inferred by treating selectors as independent. Optional pinned corpus
replay supplies exact counts. No result authorizes editing.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

MODEL = "Kurzweil PC1X"
OS = "1.01"
ALGORITHM = "structure.dsp_algorithm_selector"
DSP1 = "dsp1_function_selector_candidate"
DSP2 = "dsp2_function_selector_candidate"
FIELDS = (ALGORITHM, DSP1, DSP2)
SOURCES = ("C-PC1X-086", "C-PC1X-087")
# None = known present but exact count not published in the report.
DOMAINS = {
    1: (219, {2:99, 3:23, 4:21, 5:27, 7:6, 9:None, 11:13, 51:22, 61:5},
        {15:37, 16:None, 19:7, 22:None, 30:None, 34:None, 42:19, 45:None, 60:145}),
    2: (194, {15:56, 16:6, 19:None, 20:None, 22:38, 23:None, 27:None, 34:10, 41:5, 45:25, 60:39},
        {15:57, 16:7, 19:12, 20:None, 22:22, 23:6, 27:None, 34:10, 41:None, 45:14, 60:61}),
    4: (3, {23:3}, {42:3}),
}


def valid_code(value):
    return type(value) is int and 0 <= value <= 255


def count_bounds(domain, code, total):
    if code not in domain:
        return [0, 0]
    count = domain[code]
    if count is not None:
        return [count, count]
    # Other codes each occur at least once; selector occurs once per layer.
    remaining = total - sum(n if n is not None else 1
                            for other, n in domain.items() if other != code)
    return [1, remaining]


def _summarize(model, os_version, algorithm, dsp1, dsp2, *, replay=None, replay_method="supplied_counts_unverified"):
    """Internal classification; only the file-backed entry point attests replay."""
    result = {"scope": "factory_primary_os101", "sources": list(SOURCES),
              "status": "unknown", "editing_authorized": False,
              "compatibility": "unknown", "algorithm_layers": None,
              "dsp1_support_bounds": None, "dsp2_support_bounds": None,
              "joint_support_bounds": None, "method": None, "low_algorithm_support": None,
              "reason": "requires PC1X OS 1.01 and three raw byte codes"}
    if model != MODEL or os_version != OS or not all(map(valid_code, (algorithm, dsp1, dsp2))):
        return result
    if algorithm not in DOMAINS:
        result.update(status="not_observed", algorithm_layers=0,
                      joint_support_bounds=[0, 0], method="published_domain",
                      reason="algorithm absent in the factory corpus; legality unknown")
        return result
    total, left, right = DOMAINS[algorithm]
    a, b = count_bounds(left, dsp1, total), count_bounds(right, dsp2, total)
    joint = [max(0, a[0] + b[0] - total), min(a[1], b[1])]
    method = "published_marginal_bounds"
    if replay is not None:
        a = [sum(n for (alg, x, _), n in replay.items() if alg == algorithm and x == dsp1)] * 2
        b = [sum(n for (alg, _, y), n in replay.items() if alg == algorithm and y == dsp2)] * 2
        joint = [replay.get((algorithm, dsp1, dsp2), 0)] * 2
        method = replay_method
    status = "observed" if joint[0] > 0 else "not_observed" if joint[1] == 0 else "unknown"
    reason = {"observed": "at least one factory layer contains this combination",
              "not_observed": "combination absent in the corpus; legality unknown",
              "unknown": "marginals do not establish joint occurrence; replay needed"}[status]
    result.update(status=status, algorithm_layers=total, dsp1_support_bounds=a,
                  dsp2_support_bounds=b, joint_support_bounds=joint, method=method,
                  low_algorithm_support=total < 5, reason=reason)
    return result


def summarize(model, os_version, algorithm, dsp1, dsp2):
    """Classify published bounds without accepting caller-supplied replay data."""
    return _summarize(model, os_version, algorithm, dsp1, dsp2)


def summarize_from_files(model, os_version, algorithm, dsp1, dsp2, image_path, provenance_path):
    """Classify an exact replay only after loading and checking the pinned inputs."""
    counts = verified_replay(image_path, provenance_path)
    return _summarize(model, os_version, algorithm, dsp1, dsp2,
                      replay=counts, replay_method="pinned_corpus_replay")


def summarize_layer(profile, layer):
    """Read the inspector's existing v2 raw fields; don't trust musical labels."""
    fields = layer.get("fields", {})
    values = []
    for field in FIELDS:
        item = fields.get(field, {})
        raw = item.get("raw", {})
        values.append(raw.get("value") if raw.get("status") == "known" else None)
    return summarize(profile.get("model"), profile.get("os"), *values)


def _checked_counts(rows):
    """Require complete triples and agreement with every published marginal."""
    counts = Counter()
    for row in rows:
        triple = tuple(row.get(field) for field in FIELDS)
        if not all(map(valid_code, triple)):
            raise ValueError("incomplete or invalid corpus DSP triple")
        counts[triple] += 1
    # Cross-check complete marginals against the published evidence.
    if set(alg for alg, _, _ in counts) != set(DOMAINS):
        raise ValueError("corpus algorithm mismatch")
    for alg, (total, left, right) in DOMAINS.items():
        subset = {key: n for key, n in counts.items() if key[0] == alg}
        if sum(subset.values()) != total:
            raise ValueError("corpus layer count mismatch")
        for index, domain in ((1, left), (2, right)):
            actual = Counter()
            for key, n in subset.items():
                actual[key[index]] += n
            if set(actual) != set(domain) or any(
                n is not None and actual[code] != n for code, n in domain.items()
            ):
                raise ValueError("corpus selector support mismatch")
    return counts


def verified_replay(image_path, provenance_path):
    """Use the same pinned corpus loader and hash checks as C-PC1X-087."""
    import runpy
    root = Path(__file__).resolve().parents[1]
    audit = runpy.run_path(str(root / "coordination/coordinator-results/C-PC1X-087/domain_support_audit.py"))
    try:
        rows = audit["layers"](audit["load"](image_path, audit["IMAGE_SHA256"]),
                               audit["load"](provenance_path, audit["PROVENANCE_SHA256"]))
    except SystemExit as error:
        raise ValueError("pinned corpus input verification failed") from error
    return _checked_counts(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--os", required=True)
    parser.add_argument("algorithm", type=int)
    parser.add_argument("dsp1", type=int)
    parser.add_argument("dsp2", type=int)
    parser.add_argument("--image", type=Path)
    parser.add_argument("--provenance", type=Path)
    args = parser.parse_args(argv)
    if (args.image is None) != (args.provenance is None):
        parser.error("--image and --provenance must be supplied together")
    try:
        result = (summarize_from_files(args.model, args.os, args.algorithm, args.dsp1, args.dsp2,
                                       args.image, args.provenance)
                  if args.image else summarize(args.model, args.os, args.algorithm, args.dsp1, args.dsp2))
    except (OSError, ValueError, ImportError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
