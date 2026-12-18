"""Audit pinned historical captures; detailed records stay outside Git."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from tools.pc1x_discovery.engine import decode_observed_program
from tools.pc1x_discovery.local_output import write_json
from tools.pc1x_discovery.preset_alignment import PIANO_SHA256
from tools.verify_program_identity import CONTEXT, IDENTITY, verify


def digest(raw):
    return sha256(raw).hexdigest()


def classify(raw):
    result = verify(raw, digest(raw), CONTEXT)
    if result["status"] == "PASS":
        return "program_verified", result
    valid_envelope = (len(raw) >= 8 and raw[:4] == IDENTITY[:4]
                      and raw[-1] == 247 and all(b < 128 for b in raw[1:-1]))
    if not valid_envelope:
        return "invalid_envelope", result
    if ((len(raw), raw[4:7]) in ((16, b"\x02\x01\x0a"), (17, b"\x03\x01\x0a"))):
        return "short_response", result
    if raw[:7] == IDENTITY and raw[7:9] != b"\x01\x02":
        try:
            decode_observed_program(raw, allow_attested_selector=True)
        except ValueError:
            return "invalid_program", result
        # The format checks pass with selector relaxed, but the selector is
        # not attested by the Program identity verifier for this digest.
        return "unattested_selector", result
    return ("invalid_program" if raw[:7] == IDENTITY else "unclassified"), result


def changes(a, b):
    return [dict(offset=i, before=x, after=y)
            for i, (x, y) in enumerate(zip(a, b)) if x != y]


def compare_chain(baseline, variant, restore, documented, atlas):
    if not documented or any(x is None for x in (baseline, variant, restore)):
        return {"status": "indeterminate_provenance"}
    frames = (baseline, variant, restore)
    if any(classify(raw)[0] != "program_verified" for raw in frames):
        return {"status": "indeterminate_integrity_or_selector"}
    parsed = [decode_observed_program(raw, allow_attested_selector=digest(raw) == PIANO_SHA256)
              for raw in frames]
    if (len({name for name, _ in parsed}) != 1
            or len({len(body) for _, body in parsed}) != 1
            or len({raw[:13] for raw in frames}) != 1
            or len({len(raw) for raw in frames}) != 1):
        return {"status": "indeterminate_context"}
    body, changed, restored = (body for _, body in parsed)
    delta = changes(body, changed)
    for row in delta:
        offset = row["offset"]
        row["layer"] = None if offset < 290 else (offset - 290) // 232 + 1
        row["relative"] = None if offset < 290 else (offset - 290) % 232
        row["atlas_ids"] = sorted(field["id"] for field in atlas["fields"]
                                  if any(offset in group for group in field["absolute_offsets_per_layer"]))
    return dict(status="restore_exact" if baseline == restore else "restore_nonidentical",
                hashes=[digest(raw) for raw in frames], program=parsed[0][0],
                body_changes=delta, frame_changes=changes(baseline, variant),
                restore_body_changes=changes(body, restored),
                restore_frame_changes=changes(baseline, restore))


def audit(directory, inventory, chains, atlas):
    files = {path.relative_to(directory).as_posix(): path for path in directory.rglob("*.syx")}
    if len(inventory) != len(files) or {row["path"] for row in inventory} != files.keys():
        raise ValueError("capture inventory differs")
    records, raw_by_path = [], {}
    seen = set()
    for row in inventory:
        path = files[row["path"]]
        raw = path.read_bytes()
        if digest(raw) != row["sha256"] or len(raw) != row["bytes"]:
            raise ValueError("pinned capture mismatch")
        props = dict(line.split("=", 1) for line in Path(str(path) + ".properties")
                     .read_text(encoding="utf-8").splitlines() if "=" in line and not line.startswith("#"))
        metadata_ok = (props.get("fileName") == path.name and props.get("sha256") == digest(raw)
                       and props.get("byteCount") == str(len(raw))
                       and props.get("capturedAtMillis") == path.name.split("-")[1])
        category, integrity = classify(raw)
        records.append(dict(path=row["path"], sha256=digest(raw), bytes=len(raw), category=category,
                            repeat=digest(raw) in seen, metadata_ok=metadata_ok,
                            command=raw[4] if len(raw) > 4 else None, integrity=integrity))
        seen.add(digest(raw))
        if metadata_ok:
            raw_by_path[row["path"]] = raw
    comparisons = []
    pairs = set()
    for chain in chains:
        result = compare_chain(*(raw_by_path.get(chain.get(role)) for role in ("baseline", "variant", "restore")),
                               chain.get("documented", False), atlas)
        pair = tuple(result.get("hashes", [])[:2])
        result["duplicate_pair"] = bool(pair and pair in pairs)
        if pair:
            pairs.add(pair)
        comparisons.append({"context": chain, **result})
    for record in records:
        record["documented_roles"] = [
            {"chain": index, "role": role}
            for index, chain in enumerate(chains)
            for role in ("baseline", "variant", "restore")
            if chain.get(role) == record["path"] and chain.get("documented")
        ]
        record["provenance"] = ("documented_chain" if record["documented_roles"] else
                                "short_response_only" if record["category"] == "short_response" else
                                "indeterminate_chain")
    return dict(records=records, comparisons=comparisons,
                summary=dict(files=len(records), unique_hashes=len(seen),
                             categories=dict(Counter(r["category"] for r in records)),
                             metadata_mismatch=sum(not r["metadata_ok"] for r in records)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("directory", "inventory", "chains", "atlas", "local_output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    inputs = (args.inventory, args.chains, args.atlas)
    inventory, chains, atlas = (json.loads(p.read_text(encoding="utf-8")) for p in inputs)
    result = audit(args.directory, inventory, chains, atlas)
    write_json(args.local_output, result, private=True, inputs=inputs)
    print(json.dumps(result["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
