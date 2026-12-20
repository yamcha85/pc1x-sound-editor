"""Classify PC1 factory resource evidence without assigning sample names."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.inspect_sound import bounded_read, catalog_fields, profile
from tools.profile_pc2_keymap_field import DOCUMENTED_KEYMAPS
from tools.sound_inspection_extended import KEYMAP, SECONDARY
from tools.pc1x_discovery import preset_alignment
from tools.pc1x_discovery.pc1x_memory_edges import verify_provenance

COHORTS = {
    "piano": (("Stereo Grand", "Warm Grand"), "Solo Grand Piano"),
    "organ": (("Ballad Of 3 Bars", "Prog Rocker's B"), "Uptown Gospel"),
}
NAME_HINTS = {
    "piano": re.compile(r"grand|pno|pian"),
    "organ": re.compile(r"organ|b.?3|drawbar|gospel|rotary|tonewheel"),
    "synth": re.compile(r"saw|sine|square|synth|triangle"),
}


def resource_directory(image, provenance):
    native = verify_provenance(provenance)["details"]["native_loader"]
    base = preset_alignment.BLOCK_SIZE
    resources = {}
    for row in native["factory_objects"]:
        if row["family"] != 133:
            continue
        ident, size = row["ident"], row["size"]
        start = row["address"] - base
        if ident in resources or not 0 <= start <= len(image) - size or size < 6:
            raise ValueError("unbounded or ambiguous resource directory")
        record = image[start:start + size]
        tag = record[0]
        raw_size = int.from_bytes(record[2:4], "big")
        if (tag < 128 or (tag >> 2) + 96 != 133 or ((tag & 3) << 8) + record[1] != ident or
                (raw_size + 1) & ~1 != size):
            raise ValueError("resource header disagrees with the pinned directory")
        resources[ident] = record
    return resources


def split_resource(record):
    """Split a bounded resource into printable name, header remainder and payload."""
    if not isinstance(record, bytes) or len(record) < 8:
        raise ValueError("invalid or truncated resource record")
    declared_size = int.from_bytes(record[2:4], "big")
    if declared_size < 8 or (declared_size + 1) & ~1 != len(record):
        raise ValueError("resource size disagrees with bounded record")
    payload_start = 4 + int.from_bytes(record[4:6], "big")
    if not 7 < payload_start <= len(record):
        raise ValueError("invalid resource payload boundary")
    name_end = record.find(b"\0", 6, payload_start)
    if name_end <= 6 or not all(32 <= byte <= 126 for byte in record[6:name_end]):
        raise ValueError("invalid resource name or missing terminator")
    return {
        "name": record[6:name_end],
        "header_remainder": record[name_end:payload_start],
        "payload": record[payload_start:],
        "name_end": name_end,
        "payload_start": payload_start,
    }


def native_name_hint(record):
    """Describe a printable header label without exporting the label or inferring its content."""
    try:
        name = split_resource(record)["name"].decode("ascii").lower()
    except (TypeError, ValueError):
        return None
    return [category for category, pattern in NAME_HINTS.items() if pattern.search(name)]


def inspect_resources(program, directory):
    rows = []
    for layer in program["layers"]:
        fields = layer["fields"]
        primary = fields[KEYMAP]["raw"].get("value")
        second = fields[SECONDARY]["raw"].get("value")
        record = directory.get(primary)
        hints = native_name_hint(record) if record is not None else None
        rows.append({
            "layer": layer["layer"], "keymap_candidate": primary, "secondary_candidate": second,
            "directory_record_id": primary if record is not None else None,
            "lookup_class": "structural" if record is not None else "UNKNOWN",
            "semantic_class": "correlation" if hints else "UNKNOWN",
            "name_like_header": hints is not None,
            "name_category_hints": hints or [],
            "sample_content": "UNKNOWN",
        })
    return {"program": program["program"], "format": program["format"], "os": program["os"], "layers": rows}


def swapped_word(value):
    return int.from_bytes(value.to_bytes(2, "big"), "little") if value is not None else None


def cohort_audit(profiles, directory):
    def values(name, field):
        rows = profiles[name]["layers"]
        stream = (row["directory_record_id"] if field == "main" else
                  row["secondary_candidate"] if field == "secondary" else
                  swapped_word(row["keymap_candidate"]) for row in rows)
        return {ident for ident in stream if ident in directory}

    controls = {}
    for field in ("main", "secondary", "swapped_endian"):
        references = {group: set.union(*(values(name, field) for name in training))
                      for group, (training, _) in COHORTS.items()}
        outcomes = {}
        for group, (_, reserved) in COHORTS.items():
            opposite = next(name for name in COHORTS if name != group)
            held = values(reserved, field)
            own, foreign = held & references[group], held & references[opposite]
            outcomes[group] = {"held_out_records": len(held), "same_group": len(own),
                               "wrong_program_group": len(foreign), "prediction_met": bool(own) and not foreign,
                               "reference_overlap": len(references[group] & references[opposite])}
        controls[field] = outcomes

    reports = list(profiles.values())
    selectors = [[row["keymap_candidate"] for row in report["layers"]] for report in reports]
    name_hints = {group: {category: sum(category in row["name_category_hints"]
                                        for name in (*training, held) for row in profiles[name]["layers"])
                          for category in NAME_HINTS}
                  for group, (training, held) in COHORTS.items()}
    return {
        "held_out": controls,
        "reversed_layers_differ": sum(seq != seq[::-1] for seq in selectors),
        "pc2_label_id_hits": sum(value in DOCUMENTED_KEYMAPS for seq in selectors for value in seq),
        "layers": sum(map(len, selectors)),
        "resolved_layers": sum(row["directory_record_id"] is not None for report in reports for row in report["layers"]),
        "name_like_headers": sum(row["name_like_header"] for report in reports for row in report["layers"]),
        "descriptive_lexical_hints": name_hints,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--provenance", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--program")
    mode.add_argument("--audit", action="store_true")
    args = parser.parse_args(argv)
    names = [name for training, held in COHORTS.values() for name in (*training, held)] if args.audit else [args.program]
    try:
        catalog = catalog_fields(extended=True)
        parsed = {name: profile(args.image, name, args.provenance, catalog, extended=True) for name in names}
        # profile validates the pinned image and provenance. Recheck the exact bytes used for directory reads.
        image = bounded_read(args.image, 31 * preset_alignment.BLOCK_SIZE)
        digest = sha256(image).hexdigest()
        if any(digest != item["input_sha256"] for item in parsed.values()):
            raise ValueError("image changed during inspection")
        directory = resource_directory(image, bounded_read(args.provenance, 400_000))
        programs = {name: inspect_resources(item, directory) for name, item in parsed.items()}
        result = {"programs": list(programs.values()), "scope": "structural directory association on pinned OS 2.02"}
        if args.audit:
            result["audit"] = cohort_audit(programs, directory)
    except (OSError, ValueError, ImportError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
