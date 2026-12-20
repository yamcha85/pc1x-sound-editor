#!/usr/bin/env python3
"""Classify the three pinned OS resource differences by bounded record region."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from tools.inspect_pc1_resource import resource_directory, split_resource  # noqa: E402
from tools.pc1x_discovery.cpu32_trace import Image  # noqa: E402
from tools.pc1x_discovery.local_output import new_output, private_path, write_json  # noqa: E402
from tools.pc1x_discovery.pc1x_rom_loader import scan_region  # noqa: E402

OLD_SHA256 = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
NEW_SHA256 = "36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
PROVENANCE_SHA256 = "58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318"
CHANGED = (241, 242)
CONTROLS = {174: "Sawtooth Wave", 274: "Marimba"}


def load(path, expected_hash):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected_hash, str(path)
    return raw


def directory(raw):
    image = Image(raw, 65536)
    _, objects = scan_region(image, 655360, min(image.end - 655360, 1179648))
    records = {}
    for item in objects:
        if item.family != 133:
            continue
        if item.ident in records:
            raise ValueError("duplicate resource id")
        records[item.ident] = image.read(item.address, item.size)
    return records


def differences(left, right):
    return [dict(offset=index, old=before, new=after)
            for index, (before, after) in enumerate(zip(left, right, strict=True))
            if before != after]


def region(parts, offset):
    if 6 <= offset < parts["name_end"]:
        return "name"
    if parts["name_end"] <= offset < parts["payload_start"]:
        return "header_remainder"
    if parts["payload_start"] <= offset:
        return "payload"
    return "record_prefix"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path,
                        default=Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch" / "C-PC1X-080")
    args = parser.parse_args()
    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    inputs = (research / "PC1X-153" / "firmware.bin",
              research / "PC1X-063" / "firmware.bin",
              research / "PC1X-064" / "object-provenance-final.json")
    old = load(inputs[0], OLD_SHA256)
    new = load(inputs[1], NEW_SHA256)
    provenance = load(inputs[2], PROVENANCE_SHA256)
    old_records = directory(old)
    new_records = directory(new)
    assert len(old_records) == 355 and len(new_records) == 357
    assert new_records == resource_directory(new, provenance)
    common = old_records.keys() & new_records.keys()
    assert len(common) == 355
    changed = {ident for ident in common if old_records[ident] != new_records[ident]}
    assert changed == set(CHANGED)

    for ident, expected_name in CONTROLS.items():
        old_parts = split_resource(old_records[ident])
        new_parts = split_resource(new_records[ident])
        assert old_records[ident] == new_records[ident]
        assert old_parts["name"].decode("ascii") == expected_name
        assert new_parts["name"] == old_parts["name"]
    assert split_resource(old_records[241])["name"] != split_resource(old_records[242])["name"]
    assert split_resource(new_records[241])["name"] != split_resource(new_records[242])["name"]

    public_rows = {}
    private_rows = {}
    for ident in CHANGED:
        old_record, new_record = old_records[ident], new_records[ident]
        assert len(old_record) == len(new_record) and old_record[:6] == new_record[:6]
        old_parts, new_parts = split_resource(old_record), split_resource(new_record)
        delta = differences(old_record, new_record)
        expected_offsets = {241: [21], 242: [23, 330]}
        assert [row["offset"] for row in delta] == expected_offsets[ident]
        for row in delta:
            offset = row["offset"]
            row["old_region"] = region(old_parts, offset)
            row["new_region"] = region(new_parts, offset)
            row["old_payload_relative"] = (offset - old_parts["payload_start"]
                                                   if row["old_region"] == "payload" else None)
            row["new_payload_relative"] = (offset - new_parts["payload_start"]
                                                   if row["new_region"] == "payload" else None)
        public = {
            "lengths": [len(old_record), len(new_record)],
            "difference_offsets": [row["offset"] for row in delta],
            "difference_regions": [[row["old_region"], row["new_region"]] for row in delta],
            "name_lengths": [len(old_parts["name"]), len(new_parts["name"])],
            "payload_starts": [old_parts["payload_start"], new_parts["payload_start"]],
            "name_changed": old_parts["name"] != new_parts["name"],
            "header_remainder_changed": old_parts["header_remainder"] != new_parts["header_remainder"],
            "payload_changed": old_parts["payload"] != new_parts["payload"],
            "payload_relative_offsets": [[row["old_payload_relative"], row["new_payload_relative"]]
                                          for row in delta if row["old_region"] == "payload"
                                          or row["new_region"] == "payload"],
            "semantics": "UNKNOWN",
        }
        public_rows[str(ident)] = public
        private_rows[str(ident)] = {
            "old_name": old_parts["name"].decode("ascii"),
            "new_name": new_parts["name"].decode("ascii"),
            "differences": delta,
        }

    assert not public_rows["241"]["name_changed"] and not public_rows["241"]["payload_changed"]
    assert not public_rows["242"]["name_changed"] and public_rows["242"]["payload_changed"]
    assert [row["offset"] for row in differences(
        split_resource(old_records[242])["payload"], split_resource(new_records[242])["payload"]
    )] == [306]
    assert sum(len(row["difference_offsets"]) for row in public_rows.values()) == 3

    summary = {
        "status": "GO_SCOPED_REGION_CLASSIFICATION",
        "records_common": len(common),
        "records_identical": len(common) - len(changed),
        "records_different": sorted(changed),
        "controls": {str(ident): "exact name and identical record in both images" for ident in CONTROLS},
        "differences": public_rows,
        "documentary_name_lookup": "NOT RUN: both compared names are unchanged",
        "editing_authorized": False,
        "runtime_audio_semantics": "UNKNOWN",
    }
    private_path(args.output)
    for name in ("summary.json", "detail.json"):
        new_output(args.output / name, private=True, inputs=inputs)
    args.output.mkdir(parents=True, exist_ok=True)
    write_json(args.output / "summary.json", summary, private=True, inputs=inputs)
    write_json(args.output / "detail.json", private_rows, private=True, inputs=inputs)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
