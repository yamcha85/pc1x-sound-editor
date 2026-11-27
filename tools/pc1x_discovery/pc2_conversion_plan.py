"""Pinned, read-only PC2 GM to PC1X feasibility plan; never creates a patch."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from build_pc1x_parameter_registry import MATRIX, create_registry
from decode_pc2_program_objects import parse_program
from inspect_pc2_program_wire import get_messages
from validate_pc1x_parameter_patch import validate_patch
from .local_output import write_json
from .preset_alignment import MARKERS, marker_offsets, primary_records
from .solar_triangulation import decode_reported_form1_frame

GM_SHA = "51420cac4105bcef3278242621c3ac28b209f9ffee190ec41faecf5c279b3f10"
SOURCE_SHA = "5b86e49d4fe28dd73a1c9a6c9990283db461278be5bff0263708ed53391fceae"
TARGET_SHA = "44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893"
PC1_SHA = "36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
GROUPS = ("program", "keymap", "stereo", "algorithm", "dsp", "pitch", "filter", "amplifier",
          "envelope", "lfo", "modulation", "controller", "effects")
MAPPING = {"amplifier": "amplifier", "envelope": "envelope", "effects": "effects"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def make_plan(source, target, registry, statuses):
    """Create diagnostics from already validated identities and independent evidence."""
    if (target.get("os") != "1.01" or target.get("sha256") != TARGET_SHA
            or source.get("sha256") != SOURCE_SHA):
        raise ValueError("unsupported or unverified source/target identity")
    if registry.get("writable_count") != 0 or any(p["access"]["can_stage_edit"] for p in registry["parameters"]):
        raise ValueError("unexpected write capability in registry")
    rows = []
    for group in GROUPS:
        status = statuses.get(group, "unknown")
        if status not in ("unknown", "structural_match", "unsupported"):
            raise ValueError("unsupported evidence status")
        category = MAPPING.get(group, group)
        ids = sorted(p["id"] for p in registry["parameters"] if p["category"] == category)
        reason = {"unknown": "No verified target semantics or dependency mapping for this context.",
                  "structural_match": "Only structural correspondence is established; target semantics unknown.",
                  "unsupported": "Context explicitly marked unsupported; no conversion is authorized."}[status]
        rows.append({"group": group, "candidate_registry_ids": ids, "compatibility": status,
                     "evidence": "PC1X-077/078 and existing registry; scope in report", "blocking_reason": reason})
    plan = {"diagnostic_schema": "pc1x-conversion-feasibility/1", "mode": "read_only_diagnostic",
            "can_apply": False, "can_export_installable": False, "can_transmit": False,
            "source": source, "target": target, "groups": rows,
            "writable_registry_fields": 0, "all_dependencies_verified": False}
    rejection = validate_patch(plan, registry=registry)
    if rejection["can_apply"] is not False or rejection["status"] != "invalid":
        raise ValueError("diagnostic unexpectedly accepted as patch")
    return plan


def run(archive_path, target_path, image_path, os_version):
    archive, target_frame, image = [Path(p).read_bytes() for p in (archive_path, target_path, image_path)]
    if (sha(archive), sha(target_frame), sha(image), os_version) != (GM_SHA, TARGET_SHA, PC1_SHA, "1.01"):
        raise ValueError("input or target OS does not match pinned evidence")
    messages = get_messages(archive)
    parsed = [parse_program(message) for message in messages]
    if len(parsed) != 128:
        raise ValueError("unexpected PC2 GM bank geometry")
    candidates = [p for p in parsed if p["name"] == "Sawtooth Wave"]
    if len(candidates) != 1:
        raise ValueError("candidate identity ambiguous")
    candidate = candidates[0]
    body = candidate["data"]
    if (sha(candidate["original"]) != SOURCE_SHA or candidate["program_id_field"] != 210
            or len(body) != 754 or not candidate["reencode_same_except_padding"]
            or candidate["unused_padding_value"] != 0
            or sum(candidate["encoded"]) & 127 != candidate["checksum_byte"]):
        raise ValueError("candidate framing, checksum or identity mismatch")
    target = decode_reported_form1_frame(target_frame)
    if target["trailing_value"] != 0 or not target["prefix"].endswith(b"\0Solar Lead\0\x01"):
        raise ValueError("unexpected target frame identity or padding")
    layers = [body[290 + i * 232:290 + (i + 1) * 232] for i in range(2)]
    groups = [layer[182:230] for layer in layers]
    if any(len(g) != 48 or tuple(g[::16]) != MARKERS for g in groups):
        raise ValueError("candidate DSP geometry unknown")
    records = primary_records(image)
    per_record = []
    for record in records.values():
        offsets = sorted(x for x in marker_offsets(record, MARKERS) if x + 48 <= len(record))
        if any(b - a < 48 for a, b in zip(offsets, offsets[1:])):
            raise ValueError("overlapping PC1 record groups")
        per_record.append([record[x:x + 48] for x in offsets])
    full = sum(group == groups for group in per_record)
    individual = [sum(group == other for row in per_record for other in row) for group in groups]
    if candidate["name"].encode("ascii") in records or full:
        raise ValueError("candidate not distinct in Primary inventory")
    registry = create_registry(json.loads(MATRIX.read_text(encoding="utf-8")))
    source = {"model": "PC2", "program": candidate["name"], "id_field": candidate["program_id_field"],
              "sha256": SOURCE_SHA, "archive_sha256": GM_SHA, "layer_count": 2}
    destination = {"model": "PC1X", "os": os_version, "program": "Solar Lead User 001",
                   "sha256": TARGET_SHA, "os_provenance": "historical observation, not encoded in frame"}
    plan = make_plan(source, destination, registry, {})
    plan["inventory"] = {"pc1_primary_records": len(records), "same_name": False,
                         "ordered_group_matches": full, "individual_group_matches": individual,
                         "pc1_whole_repertoire": "unknown", "positive_control": "PC1X-077 accepted 4/4"}
    plan["counts"] = dict(Counter(row["compatibility"] for row in plan["groups"]))
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pc2_archive", type=Path)
    parser.add_argument("pc1x_reference", type=Path)
    parser.add_argument("pc1_factory_image", type=Path)
    parser.add_argument("--target-os", required=True)
    parser.add_argument("--local-output", type=Path, required=True)
    args = parser.parse_args()
    inputs = (args.pc2_archive, args.pc1x_reference, args.pc1_factory_image)
    try:
        plan = run(*inputs, args.target_os)
        write_json(args.local_output, plan, private=True, inputs=inputs)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps({"status": "NO-GO", "can_apply": False, "counts": plan["counts"],
                      "inventory": plan["inventory"]}, sort_keys=True))


if __name__ == "__main__":
    main()
