"""Infer read-only codec hypotheses from annotated discovery pairs."""
import argparse
import hashlib
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import re

from .engine import analyze, require_keys, sample, strict_load

CONTEXT = ("program", "slot", "os", "layer", "algorithm")
DECIMAL = re.compile(r"[+-]?\d+(?:\.\d+|/[1-9]\d*)?")


def rational(value):
    if not isinstance(value, str) or not DECIMAL.fullmatch(value):
        raise ValueError("numeric labels must be exact decimal or rational strings")
    return Fraction(value)


def model_rank(entry, width):
    model, _ = entry
    check, formula = model["holdout"], model["formula"]
    full_mask = (1 << (8 * width)) - 1
    cost = {"unsigned": 0, "signed": 0, "biased": 1, "affine": 2, "enum": 3}[formula["kind"]]
    if "mask" in formula and formula["mask"] != full_mask:
        cost += 2
    return check["contradictions"], -check["support"], check["untested"], cost


def score(predict, points):
    counts = dict(support=0, contradictions=0, untested=0)
    for code, value in points:
        prediction = predict(code)
        key = "untested" if prediction is None else "support" if prediction == value else "contradictions"
        counts[key] += 1
    return counts


def fit_models(train, holdout, width, numeric):
    """Return exact fits to training data, including any that fail holdout."""
    candidate_models = []

    def record(formula, predict):
        train_counts = score(predict, train)
        if train_counts["contradictions"] or train_counts["untested"]:
            return
        checked = score(predict, holdout)
        candidate_models.append((dict(formula=formula, fit=train_counts, holdout=checked), predict))

    if len({code for code, _ in train}) < 2:
        return candidate_models
    lookup = dict(train)
    record({"kind": "enum", "entries": {str(code): str(value) for code, value in sorted(lookup.items())}},
           lookup.get)
    if not numeric:
        return candidate_models
    bits = width * 8
    for endian in (("big",) if width == 1 else ("big", "little")):
        def word(code, endian=endian):
            return int.from_bytes(code.to_bytes(width, "big"), endian)

        changed_bits = 0
        first = word(train[0][0])
        for code, _ in train:
            changed_bits |= first ^ word(code)
        for start in range(bits):
            for length in range(1, bits - start + 1):
                field_mask = (1 << length) - 1
                mask = field_mask << start
                if changed_bits & ~mask:
                    continue
                for signed in (False, True):
                    def decode(code, word=word, mask=mask, start=start, length=length, signed=signed):
                        field = (word(code) & mask) >> start
                        return field - (1 << length) if signed and field >= (1 << (length - 1)) else field

                    points = sorted({(decode(code), value) for code, value in train})
                    if len({x for x, _ in points}) < 2:
                        continue
                    x0, y0 = points[0]
                    x1, y1 = points[-1]
                    if len(points) == 2 and y1 - y0 != x1 - x0:
                        continue
                    scale = (y1 - y0) / (x1 - x0)
                    bias = y0 - scale * x0
                    if not scale:
                        continue
                    kind = "affine" if scale != 1 else "biased" if bias else "signed" if signed else "unsigned"
                    record(dict(kind=kind, endian=endian, mask=mask, shift=start, signed=signed,
                                scale=str(scale), bias=str(bias)),
                           lambda code, decode=decode, scale=scale, bias=bias: decode(code) * scale + bias)
    return candidate_models


def collect(discovery, annotations, directory):
    by_id = {pair["id"]: pair for pair in discovery["experiments"]}
    diffs = {row["id"]: row for row in analyze(discovery, directory)["experiments"]}
    cases = defaultdict(list)
    rejected = defaultdict(lambda: defaultdict(int))
    ids = set()
    for a in annotations:
        require_keys(a, ("experiment", "candidate", "offset", "width", "kind", "unit", "condition",
                         "before", "after", "capture_group", "split"), "annotation")
        if (not all(isinstance(a[k], str) and a[k].strip() for k in
                    ("experiment", "candidate", "unit", "condition", "capture_group"))
                or a["experiment"] not in by_id or a["experiment"] in ids
                or a["kind"] not in ("numeric", "enum") or a["split"] not in ("fit", "holdout")
                or type(a["offset"]) is not int or a["offset"] < 0
                or type(a["width"]) is not int or a["width"] not in (1, 2, 3, 4)):
            raise ValueError("invalid or duplicate annotation")
        ids.add(a["experiment"])
        pair, diff = by_id[a["experiment"]], diffs[a["experiment"]]
        offset, width = a["offset"], a["width"]
        context = diff["context"]
        body_bytes = diff["before_metadata"]["body_bytes"]
        if offset + width > body_bytes:
            raise ValueError("annotated field outside body")
        key = (a["candidate"], pair["source"], pair["layout"], body_bytes, pair["action"],
               *(context[k] for k in CONTEXT), a["condition"], offset, width, a["kind"], a["unit"])
        cases[key]  # Preserve cases whose evidence is entirely ineligible.
        if diff["confounders"]:
            rejected[key]["confounded"] += 1
            continue
        if not diff["changes"]:
            rejected[key]["unchanged"] += 1
            continue
        if any(not offset <= c["offset"] < offset + width for c in diff["changes"]):
            rejected[key]["outside_field"] += 1
            continue
        labels = (a["before"], a["after"])
        if any(v is None or v == "UNKNOWN" for v in labels):
            rejected[key]["unknown_semantics"] += 1
            continue
        if any(not isinstance(v, str) or not v.strip() for v in labels):
            raise ValueError("semantic labels must be strings")
        labels = tuple(rational(v) for v in labels) if a["kind"] == "numeric" else labels
        observations = []
        for side, label in zip(("before", "after"), labels):
            spec = pair[side]
            body = sample(spec, directory)
            bits = int.from_bytes(body[offset:offset + width], "big")
            observations.append((hashlib.sha256(body).hexdigest(), bits, label))
        cases[key].append((a["experiment"], a["split"], a["capture_group"], observations))
    return cases, rejected


def independent_points(rows):
    group_splits, body_splits = defaultdict(set), defaultdict(set)
    for _, split, capture_group, observations in rows:
        group_splits[capture_group].add(split)
        for digest, _, _ in observations:
            body_splits[digest].add(split)
    kept = dict(fit={}, holdout={})
    tainted_groups = {group for _, split, group, observations in rows if split == "holdout"
                      and (len(group_splits[group]) > 1
                           or any(len(body_splits[digest]) > 1 for digest, _, _ in observations))}
    references = []
    duplicates = leakage = 0
    for ident, split, group, observations in rows:
        if split == "holdout" and group in tainted_groups:
            leakage += 1
            continue
        references.append(dict(experiment=ident, capture_group=group, split=split,
                               before_body_sha256=observations[0][0], after_body_sha256=observations[1][0]))
        for digest, code, value in observations:
            token = (digest, value)
            if token in kept[split]:
                duplicates += 1
            kept[split][token] = (code, value)
    return kept, references, duplicates, leakage


def infer(discovery, annotations, directory):
    cases, rejected = collect(discovery, annotations, directory)
    reports = []
    proposal_candidates = []
    for key, rows in sorted(cases.items()):
        candidate, source, layout, size, action, *rest = key
        program, slot, os, layer, algorithm, condition, offset, width, kind, unit = rest
        kept, references, duplicates, leakage = independent_points(sorted(rows))
        train, holdout = sorted(kept["fit"].values()), sorted(kept["holdout"].values())
        values_by_code = defaultdict(set)
        for code, value in train + holdout:
            values_by_code[code].add(value)
        contradictions = sum(len(values) > 1 for values in values_by_code.values())
        models = fit_models(train, holdout, width, kind == "numeric") if not contradictions else []
        models.sort(key=lambda entry: model_rank(entry, width))
        survivors = [(m, predict) for m, predict in models if not m["holdout"]["contradictions"]]
        observed = sorted(values_by_code)
        unseen = (1 << (8 * width)) - len(observed)
        if contradictions or (models and not survivors):
            status = "contradicted"
        elif len({code for code, _ in train}) < 3 or not models:
            status = "insufficient"
        elif not holdout:
            status = "fit_only"
        elif len(survivors) > 1:
            status = "ambiguous"
        elif survivors[0][0]["holdout"]["support"] == len(holdout):
            status = "holdout_supported"
        else:
            status = "insufficient"
        missing = []
        if not holdout:
            missing.append("independent holdout")
        if len({code for code, _ in train}) < 3:
            missing.append("third distinct fit code")
        if unseen:
            missing.append("unsampled code domain")
        report = dict(candidate=candidate, source=source, layout=layout, body_bytes=size, action=action,
                      context=dict(program=program, slot=slot, os=os, layer=layer, algorithm=algorithm),
                      condition=condition, offset=offset, width=width, kind=kind, unit=unit,
                      confidence=status, references=references, fit_points=len(train), holdout_points=len(holdout),
                      fit_groups=len({ref["capture_group"] for ref in references if ref["split"] == "fit"}),
                      holdout_groups=len({ref["capture_group"] for ref in references if ref["split"] == "holdout"}),
                      duplicate_observations=duplicates, rejected_pairs=sum(rejected[key].values()),
                      rejection_reasons=dict(rejected[key]),
                      leaking_holdout_pairs=leakage, contradictory_codes=contradictions,
                      observed_codes=observed, untested_code_count=unseen, missing_evidence=missing,
                      models=[model for model, _ in models])
        reports.append(report)
        if width == 1:
            possible = set(range(256))
        else:
            possible = {code ^ (1 << bit) for code in observed for bit in range(8 * width)}
            possible.update((0, (1 << (8 * width)) - 1))
        differences = []
        if len(survivors) > 1:
            for code in sorted(possible - values_by_code.keys()):
                outcomes = sorted({str(outcome) for _, predict in survivors
                                   if (outcome := predict(code)) is not None})
                if len(outcomes) > 1:
                    differences.append((len(outcomes), code, outcomes))
        best = max(differences, key=lambda item: (item[0], -item[1]), default=None)
        if best or missing or status == "contradicted":
            proposal_candidates.append((best[0] if best else 0, len(reports) - 1, best))
    proposals = []
    for gain, index, best in sorted(proposal_candidates, key=lambda item: (-item[0], item[1]))[:2]:
        expected = best[2] if best else [
            "A matching observation supports replication; a conflicting observation requires revisiting the context or model."
        ]
        proposals.append(dict(case_index=index, gain=gain, code=best[1] if best else None,
                              expected=expected,
                              prerequisite="Find a retained offline pair with explicit semantic labels, an isolated change and an independent capture group.",
                              stop="Stop after one discriminating pair or when the retained set has no eligible match."))
    return dict(schema_version="pc1x-semantic-codec/1", storage="local_only", writable_fields=0,
                cases=reports, next_experiments=proposals)


def public_summary(report):
    """Only aggregate counts from a fixed vocabulary; intentionally ignores input strings."""
    categories = ("contradicted", "insufficient", "fit_only", "ambiguous", "holdout_supported")
    return dict(schema_version="pc1x-semantic-codec-summary/1", storage="review_required", writable_fields=0,
                case_counts={status: sum(row["confidence"] == status for row in report["cases"]) for status in categories},
                proposal_count=len(report["next_experiments"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--public-summary", action="store_true", help="emit only aggregate counts")
    args = parser.parse_args()
    try:
        source = strict_load(args.input)
        require_keys(source, ("schema_version", "discovery", "annotations"), "semantic input")
        if source["schema_version"] != "pc1x-semantic-input/1" or not isinstance(source["annotations"], list):
            raise ValueError("unsupported semantic input")
        if not args.public_summary and any((p / ".git").exists() for p in args.output.resolve().parents):
            raise ValueError("detailed report is local_only; write it outside a Git worktree")
        report = infer(source["discovery"], source["annotations"], args.input.resolve().parent)
        output = public_summary(report) if args.public_summary else report
        args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (ValueError, TypeError, OSError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
