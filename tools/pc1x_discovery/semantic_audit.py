"""Reproduce the PC1X-060 audit against retained local artifacts."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from .engine import analyze, strict_load
from .semantic import infer, public_summary

COARSE = "filter_coarse_candidate_unverified"
NEGATIVE = "filter_source1_depth_candidate"
POSITIVE = "filter_max_depth_candidate"


def checked(path, expected=None):
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if expected is not None and digest != expected:
        raise ValueError(f"hash mismatch: {path.name}")
    return data, digest


def audit(root, scratch):
    research = root / "research"
    experiments, annotations = [], []
    discovery = dict(schema_version="pc1x-discovery-experiments/1", experiments=experiments)

    def spec(path, expected=None, source="PC2_GUI", program="Solar Lead", algorithm="1", size=None):
        data, digest = checked(path, expected)
        return dict(path=str(path), sha256=digest, codec="decoded_body" if source == "PC2_GUI" else "pc1x_observed_form1",
                    bytes=len(data), body_bytes=size if size else len(data), program=program,
                    slot="PC2 editor object" if source == "PC2_GUI" else "User 001",
                    os="PC2 Manager 1.1" if source == "PC2_GUI" else "1.01",
                    layer=0, algorithm=algorithm, timestamp=None)

    def add(ident, candidate, offset, before, after, labels, group, condition, unit="ct", width=1,
            kind="numeric", source="PC2_GUI", split="fit"):
        experiments.append(dict(id=ident, source=source, action=candidate, before=before, after=after,
                                confounders=[], layout="UNKNOWN" if source == "PC2_GUI" else "pc1x_observed_290_232"))
        annotations.append(dict(experiment=ident, candidate=candidate, offset=offset, width=width,
                                kind=kind, unit=unit, condition=condition, before=labels[0], after=labels[1],
                                capture_group=group, split=split))

    octave = research / "pc2-filter-coarse-octaves-2026-11-13"
    original_filter = research / "pc2-editor-filter-reference-2026-11-11"
    base = spec(original_filter / "filter-c3.body", "4a72cf7805b310af8e596bc4a1d2b73eb54b0a96d83f155f39c6d17f2e701efa")
    targets = (
        ("c4", original_filter / "filter-c4.body", "60", "e681b88d06f6932e93aefc4cca1ff2c934e42d523b451b9c93c74b48b8b5f280"),
        ("csharp3", original_filter / "filter-csharp3.body", "49", "2ec8a83f16fd2e74b0b29412d6df378c521397fcdc28353a4ce876f68cb70725"),
    )
    for name, path, label, digest in targets:
        add("coarse-" + name, COARSE, 378, base, spec(path, digest), ("48", label), "coarse-11-Nov",
            "2POLE LOWPASS", unit="MIDI note number (C4=60)")
    c2 = spec(octave / "c2.body", "898244c377ce7b9ab56bc976ae6832a81120960b80ed14c954758736e12a3952")
    c5 = spec(octave / "c5.body", "8a6dc9a339c08274d3de73743e9bb56a70ec008a27a6a37e7f21e98d457c2e29")
    add("coarse-octave-holdout", COARSE, 378, c2, c5, ("36", "72"), "coarse-13-Nov", "2POLE LOWPASS",
        unit="MIDI note number (C4=60)", split="holdout")

    directories = (("pc2-modulation-2026-11-13", ("filter-lfo-depth",), NEGATIVE, "Source 1 LFO1; Natural OFF"),
                   ("pc2-source2-2026-11-13", ("filter", "max"), POSITIVE, "Source 2 ON, Depth Data; Natural OFF"),
                   ("pc2-source2-2026-11-13", ("pitch", "max"), "pitch_max_depth_candidate", "Pitch; Natural OFF"))
    points = {}
    for name, selector, candidate, condition in directories:
        folder = research / name
        ledger = strict_load(folder / "manifest.json")
        points[candidate] = set()
        for row in ledger["samples"]:
            tag = (row["field"],) if "field" in row else (row["page"], row["parameter"])
            if row["reset"] or tag != selector:
                continue
            baseline_hash = ledger["lfo_baseline_sha256"] if candidate == NEGATIVE else ledger["baseline_sha256"]
            before = spec(folder / (row["baseline"] + ".body"), baseline_hash)
            after = spec(folder / row["sample"], row["sha256"])
            labels = tuple(row[key].removesuffix(" ct") for key in ("baseline_display", "displayed"))
            add(row["sample"], candidate, row["pc2_offset"], before, after, labels, name, condition)
            for item, label in zip((before, after), labels):
                body, _ = checked(Path(item["path"]), item["sha256"])
                points[candidate].add((int.from_bytes(body[row["pc2_offset"]:row["pc2_offset"]+1], "big", signed=True), int(label)))

    layer_fields = research / "pc2-editor-layer1-fields-2026-11-12"
    ledger = strict_load(layer_fields / "manifest.json")
    env2_points = set()
    for row in ledger["variants"]:
        if row["parameter"] != "Source 1 Depth":
            continue
        before = spec(layer_fields / "control.body", ledger["control_sha256"])
        after = spec(layer_fields / row["sample"], row["sha256"])
        label = row["displayed_pc2"].removesuffix(" ct")
        add(row["sample"], NEGATIVE, row["pc2_body_offset"],
            before, after, ("-1700", label), "pc2-layer1-fields", "Source 1 ENV2; Natural ON")
        offset = row["pc2_body_offset"]
        for item, display in ((before, "-1700"), (after, label)):
            body, _ = checked(Path(item["path"]), item["sha256"])
            env2_points.add((int.from_bytes(body[offset:offset+1], "big", signed=True), int(display)))

    archived_dsp = strict_load(Path(__file__).resolve().parents[2] / "coordination/results/PC1X-006/manifest.json")
    extracted = {}
    for name in ("base", "dist", "third"):
        record = archived_dsp["samples"][name]
        archive, _ = checked(root / record["path"], record["sha256"])
        if len(archive) != record["bytes"]:
            raise ValueError(f"DSP2 archive size mismatch: {name}")
        target = scratch / (name + ".body")
        target.write_bytes(archive[50374:50374 + 1096])
        extracted[name] = spec(target, algorithm="2")
    for name, label in (("dist", "DIST"), ("third", "SW+SHP")):
        add("dsp2-" + name, "dsp2_function_selector_candidate", 393, extracted["base"], extracted[name],
            ("SHAPER", label), "pc2-dsp2", "Algorithm 2; Natural ON", kind="enum", unit="function")

    stereo = research / "pc2-editor-stereo-keymaps-2026-11-12"
    stereo_base = spec(stereo / "control.body", "1c5c0bbb308de8968ebeae83c66cfcdb9681b5cbe7f00668dfdd4e0ff6ee3391",
                       program="Stereo Grand", algorithm="stereo control context")
    for name, candidate, labels, offset, digest in (
            ("keymap1", "keymap_id_candidate", ("Piano mp Left", "Piano mp Right"), 356,
             "078a233a0d5e8a8cf11d4ec8cfebbe5639d7fd72a3545b4d2b944fe211c733fd"),
            ("keymap2", "stereo_keymap_selector_b_candidate", ("Piano mp Right", "Piano 3Vel L"), 352,
             "ff0abcd38aa4f5c9a7533c6c7ab6ebb5491955a8b707da2ff04dc662834d9cf9")):
        add(name, candidate, offset, stereo_base,
            spec(stereo / (name + ".body"), digest, program="Stereo Grand", algorithm=stereo_base["algorithm"]),
            labels, "pc2-stereo-keymaps", "Stereo ON", kind="enum", unit="keymap label", width=2)

    history = strict_load(Path(__file__).resolve().parents[2] / "coordination/results/PC1X-059/historical-observations.json")
    for item in history["observations"]:
        if item["source"] != "PC1X_READBACK":
            continue
        folder = research / "captures" / ("2026-11-12-isolated-filter-proof" if item["case"] == "filter_coarse"
                                          else "2026-11-11-keymap-proof")
        frames = {checked(path)[1]: path for path in sorted(folder.glob("*.syx"))}
        before, after = (spec(frames[item[k]], item[k], source="PC1X_READBACK", size=1218)
                         for k in ("before_sha256", "after_sha256"))
        coarse = item["case"] == "filter_coarse"
        add("readback-" + item["case"], COARSE if coarse else "keymap_id_candidate",
            474 if coarse else 452, before, after, (None, None), str(folder.name), "historical readback",
            source="PC1X_READBACK", width=1 if coarse else 2)

    diff = analyze(discovery, scratch)
    expected_isolated = {annotation["experiment"] for annotation in annotations} - {"dsp2-third"}
    targets = {a["experiment"]: (a["offset"], a["width"]) for a in annotations}
    for row in diff["experiments"]:
        offset, width = targets[row["id"]]
        changed = [c["offset"] for c in row["changes"]]
        if row["id"] in expected_isolated:
            if len(changed) != 1 or not offset <= changed[0] < offset + width:
                raise ValueError(f"audited pair changed outside its expected field: {row['id']}")
        elif changed != [393, 421]:
            raise ValueError("DSP2 induced change did not reproduce")
    report = infer(discovery, annotations, scratch)
    for filename, value in (("annotated-input-local.json", dict(schema_version="pc1x-semantic-input/1",
                            discovery=discovery, annotations=annotations)), ("discovery-local.json", diff)):
        (scratch / filename).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    # Test the reflection of the measured negative outer band on the separate
    # positive field; these fields and capture conditions remain distinct.
    negative, positive = points[NEGATIVE], points[POSITIVE]
    (x0, y0), *_, (x1, y1) = sorted(negative)
    slope = Fraction(y1 - y0, x1 - x0)
    intercepts = {abs(y) - slope * abs(code) for code, y in negative}
    if len(negative) < 3 or len(positive) < 3 or len(intercepts) != 1:
        raise ValueError("insufficient evidence for cross-field comparison")
    intercept = intercepts.pop()
    if not all(code < 0 and y < 0 for code, y in negative) or not all(code > 0 and y > 0 for code, y in positive):
        raise ValueError("mixed signs in compared segments")
    match = sum(y == slope * code + intercept for code, y in positive)
    env2_match = sum(abs(y) == slope * abs(code) + intercept for code, y in env2_points)
    (scratch / "cross-field-local.json").write_text(json.dumps({
        "slope": str(slope), "magnitude_intercept": str(intercept),
        "negative_fit": sorted(negative), "positive_comparison": sorted(positive),
        "other_negative_condition": sorted(env2_points),
    }, indent=2) + "\n", encoding="utf-8")
    return report, dict(negative_points=len(negative), positive_points=len(positive), reflected_matches=match,
                        env2_points=len(env2_points), env2_matches=env2_match,
                        audited_pairs=len(experiments), induced_pairs=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="workspace containing retained research and tmp folders")
    parser.add_argument("scratch", type=Path, help="output directory outside Git")
    args = parser.parse_args()
    scratch = args.scratch.resolve()
    if any((p / ".git").exists() for p in (scratch, *scratch.parents)):
        parser.error("scratch must be outside Git")
    scratch.mkdir(parents=True, exist_ok=True)
    report, audit_summary = audit(args.root.resolve(), scratch)
    (scratch / "historical-local.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(dict(public_summary(report), audit=audit_summary), sort_keys=True))


if __name__ == "__main__":
    main()
