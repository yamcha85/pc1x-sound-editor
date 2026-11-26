"""Verify local PC2 Filter Depth sweeps and report aggregate evidence."""
import argparse
import hashlib
import json
from pathlib import Path

from .engine import analyze, strict_load
from .semantic import infer, public_summary

BODY_START = 50374
BODY_BYTES = 1096
FIELDS = {"source1": (383, "filter_source1_depth_candidate"),
          "source2_max": (386, "filter_max_depth_candidate")}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify(ledger, scratch):
    baseline_archive = (scratch / ledger["baseline"]).read_bytes()
    if digest(baseline_archive) != ledger["baseline_sha256"]:
        raise ValueError("baseline SHA-256 mismatch")
    experiments, annotations, observations = [], [], []
    discovery = dict(schema_version="pc1x-discovery-experiments/1", experiments=experiments)

    def save_body(ident, archive):
        body = archive[BODY_START:BODY_START + BODY_BYTES]
        if len(body) != BODY_BYTES:
            raise ValueError("invalid archive or Solar Lead body")
        file = scratch / (ident + ".body")
        file.write_bytes(body)
        return dict(path=file.name, sha256=digest(body), codec="decoded_body", bytes=len(body),
                    body_bytes=len(body), program="Solar Lead", slot="PC2 editor object",
                    os="PC2 Manager 1.1", layer=0, algorithm="1 / 2POLE LOWPASS", timestamp=None)

    baseline = save_body("depth-control", baseline_archive)
    restored = {}
    for name, info in ledger["restores"].items():
        post = (scratch / info["archive"]).read_bytes()
        if digest(post) != info["sha256"]:
            raise ValueError(f"{name}: restore hash mismatch")
        restored[name] = post == baseline_archive
    for row in ledger["samples"]:
        name, field = row["id"], row["field"]
        offset, candidate = FIELDS[field]
        modified = (scratch / row["archive"]).read_bytes()
        image = (scratch / row["screenshot"]).read_bytes()
        if digest(modified) != row["sha256"] or digest(image) != row["screenshot_sha256"]:
            raise ValueError(f"{name}: archive or screenshot hash mismatch")
        if len(modified) != len(baseline_archive):
            raise ValueError(f"{name}: archive size changed")
        changes = [i for i, (a, b) in enumerate(zip(baseline_archive, modified)) if a != b]
        if changes != [BODY_START + offset]:
            raise ValueError(f"{name}: archive changed outside the isolated depth field")
        experiments.append(dict(id=name, source="PC2_GUI", action=candidate, layout="UNKNOWN", confounders=[],
                                before=baseline, after=save_body(name, modified)))
        annotations.append(dict(experiment=name, candidate=candidate, offset=offset, width=1, kind="numeric",
                                unit="ct", condition="Natural OFF; Source 1 LFO1; Source 2 ON/Data",
                                before=str(ledger["baseline_cents"][field]), after=str(row["cents"]),
                                capture_group=f"offline-sweep-{field}", split="fit"))
        code = int.from_bytes(modified[BODY_START + offset:BODY_START + offset + 1], "big", signed=True)
        observations.append(dict(field=field, signed_code=code, cents=row["cents"]))
    diff = analyze(discovery, scratch)
    semantic = infer(discovery, annotations, scratch)
    left = {-o["signed_code"]: -o["cents"] for o in observations
            if o["field"] == "source1" and o["signed_code"] <= 0}
    right = {o["signed_code"]: o["cents"] for o in observations
             if o["field"] == "source2_max" and o["signed_code"] >= 0}
    matched = sorted(left.keys() & right.keys())
    source1_positive = {o["signed_code"]: o["cents"] for o in observations
                        if o["field"] == "source1" and o["signed_code"] > 0}
    source2_negative = {-o["signed_code"]: -o["cents"] for o in observations
                        if o["field"] == "source2_max" and o["signed_code"] < 0}
    cross_sign_checks = [value == left[code] for code, value in source1_positive.items() if code in left]
    cross_sign_checks += [value == right[code] for code, value in source2_negative.items() if code in right]
    summaries = dict(isolated_pairs=len(observations), restores_byte_identical=restored,
                     reflected_comparisons=len(matched), reflected_agreements=sum(left[i] == right[i] for i in matched),
                     within_field_sign_checks=len(cross_sign_checks), within_field_sign_agreements=sum(cross_sign_checks),
                     semantic_summary=public_summary(semantic))
    detailed = dict(observations=observations, discovery=diff, inference=semantic,
                    reflected_comparisons=[dict(magnitude=i, negative=left[i], positive=right[i]) for i in matched])
    return summaries, detailed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    path = args.ledger.resolve()
    if any((parent / ".git").exists() for parent in path.parents):
        parser.error("place the private ledger and archive copies outside a Git worktree")
    summary, detailed = verify(strict_load(path), path.parent)
    (path.parent / "depth-followup-local.json").write_text(json.dumps(detailed, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
