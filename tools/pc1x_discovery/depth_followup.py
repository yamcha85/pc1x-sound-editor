"""Verify local PC2 Filter Depth sweeps and report aggregate evidence."""
import argparse
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re
from tempfile import TemporaryDirectory

from .engine import analyze, strict_load
from .local_output import private_path, write_json
from .semantic import infer, public_summary

BODY_START = 50374
BODY_BYTES = 1096
FIELDS = {"source1": (383, "filter_source1_depth_candidate"),
          "source2_max": (386, "filter_max_depth_candidate")}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def ledger_path(directory, value):
    if not isinstance(value, str) or not value:
        raise ValueError("ledger paths must be relative filenames")
    named, windows = Path(value), PureWindowsPath(value)
    if named.is_absolute() or windows.anchor or ".." in named.parts or ".." in windows.parts:
        raise ValueError("ledger path escapes its directory")
    directory = Path(directory).resolve()
    current = directory
    for piece in named.parts:
        current = current / piece
        if current.is_symlink():
            raise ValueError("ledger paths must not follow symlinks")
    if not current.resolve().is_relative_to(directory) or not current.is_file():
        raise ValueError("ledger input is not a contained file")
    return current


def preflight(ledger, directory):
    baseline = ledger_path(directory, ledger["baseline"])
    restores = {name: ledger_path(directory, row["archive"]) for name, row in ledger["restores"].items()}
    files = []
    ids = {"depth-control"}
    for row in ledger["samples"]:
        ident = row["id"]
        if not isinstance(ident, str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", ident) is None:
            raise ValueError("invalid ledger sample ID")
        canonical = ident.casefold()
        if canonical in ids:
            raise ValueError("duplicate ledger sample ID")
        ids.add(canonical)
        files.append((ledger_path(directory, row["archive"]), ledger_path(directory, row["screenshot"])))
    return baseline, restores, files


def labels_by_code(observations):
    fields = {field: {} for field in FIELDS}
    for row in observations:
        labels = fields[row["field"]]
        code, cents = row["signed_code"], row["cents"]
        if code in labels and labels[code] != cents:
            raise ValueError("conflicting labels for the same field and signed code")
        labels[code] = cents
    return fields


def verify(ledger, directory):
    inputs = preflight(ledger, directory)
    with TemporaryDirectory(prefix="pc1x-depth-") as temporary:
        return _verify(ledger, inputs, private_path(temporary))


def _verify(ledger, inputs, scratch):
    baseline_path, restore_paths, sample_paths = inputs
    baseline_archive = baseline_path.read_bytes()
    if digest(baseline_archive) != ledger["baseline_sha256"]:
        raise ValueError("baseline SHA-256 mismatch")
    experiments, annotations, observations = [], [], []
    discovery = dict(schema_version="pc1x-discovery-experiments/1", experiments=experiments)

    def save_body(ident, archive):
        body = archive[BODY_START:BODY_START + BODY_BYTES]
        if len(body) != BODY_BYTES:
            raise ValueError("invalid archive or Solar Lead body")
        file = scratch / (ident + ".body")
        with file.open("xb") as output:
            output.write(body)
        return dict(path=file.name, sha256=digest(body), codec="decoded_body", bytes=len(body),
                    body_bytes=len(body), program="Solar Lead", slot="PC2 editor object",
                    os="PC2 Manager 1.1", layer=0, algorithm="1 / 2POLE LOWPASS", timestamp=None)

    baseline = save_body("depth-control", baseline_archive)
    restored = {}
    for name, info in ledger["restores"].items():
        post = restore_paths[name].read_bytes()
        if digest(post) != info["sha256"]:
            raise ValueError(f"{name}: restore hash mismatch")
        restored[name] = post == baseline_archive
    for row, (archive, screenshot) in zip(ledger["samples"], sample_paths, strict=True):
        name, field = row["id"], row["field"]
        offset, candidate = FIELDS[field]
        modified = archive.read_bytes()
        image = screenshot.read_bytes()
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
    fields = labels_by_code(observations)
    diff = analyze(discovery, scratch)
    semantic = infer(discovery, annotations, scratch)
    left = {-code: -cents for code, cents in fields["source1"].items() if code <= 0}
    right = {code: cents for code, cents in fields["source2_max"].items() if code >= 0}
    matched = sorted(left.keys() & right.keys())
    source1_positive = {code: cents for code, cents in fields["source1"].items() if code > 0}
    source2_negative = {-code: -cents for code, cents in fields["source2_max"].items() if code < 0}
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
    parser.add_argument("--local-output", type=Path)
    args = parser.parse_args()
    try:
        path = private_path(args.ledger)
        summary, detailed = verify(strict_load(path), path.parent)
        if args.local_output:
            write_json(args.local_output, detailed, private=True, inputs=(path,))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
