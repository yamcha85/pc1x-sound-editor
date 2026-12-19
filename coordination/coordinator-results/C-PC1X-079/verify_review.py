#!/usr/bin/env python3
"""Verify PC1X-163 record comparisons and require an unambiguous Program reference."""
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from tools.inspect_sound import compact_layers  # noqa: E402
from tools.pc1x_discovery.cpu32_trace import Image  # noqa: E402
from tools.pc1x_discovery.pc1x_rom_loader import scan_region, walk_program_tags  # noqa: E402
from tools.pc1x_discovery.preset_alignment import primary_records  # noqa: E402
from tools.sound_inspection_extended import KEYMAP, SECONDARY  # noqa: E402

OLD_SHA256 = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
NEW_SHA256 = "36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
PROVENANCE_SHA256 = "58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load_pinned(path, expected):
    raw = path.read_bytes()
    assert len(raw) > 0 and sha(raw) == expected, str(path)
    return raw


def blocks(record, sizes):
    tags, end = walk_program_tags(record, 4 + int.from_bytes(record[4:6], "big"), sizes)
    starts = [position for position, tag in tags if tag == 9]
    return [record[start:stop] for start, stop in zip(starts, (*starts[1:], end), strict=True)]


def main():
    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    old = load_pinned(research / "PC1X-153" / "firmware.bin", OLD_SHA256)
    new = load_pinned(research / "PC1X-063" / "firmware.bin", NEW_SHA256)
    provenance = load_pinned(research / "PC1X-064" / "object-provenance-final.json", PROVENANCE_SHA256)
    sizes = {int(key): value for key, value in json.loads(provenance)["details"]["native_loader"]
             ["initialized_tag_sizes"].items()}

    def extract(raw):
        image = Image(raw, 65536)
        _, objects = scan_region(image, 655360, min(image.end - 655360, 1179648))
        selected = [item for item in objects if item.family == 133]
        directory = {}
        for item in selected:
            if item.ident in directory:
                raise ValueError("duplicate resource id")
            directory[item.ident] = image.read(item.address, item.size)
        assert len(directory) == len(selected)
        return primary_records(raw), directory

    old_programs, old_resources = extract(old)
    new_programs, new_resources = extract(new)
    assert len(old_programs) == len(new_programs) == 128
    assert len(old_resources) == 355 and len(new_resources) == 357

    old_by_id = {int.from_bytes(record[:2], "big"): (name, record)
                 for name, record in old_programs.items()}
    new_by_id = {int.from_bytes(record[:2], "big"): (name, record)
                 for name, record in new_programs.items()}
    assert len(old_by_id) == len(new_by_id) == 128 and old_by_id.keys() == new_by_id.keys()
    assert all(old_by_id[ident][0] == new_by_id[ident][0] for ident in old_by_id)
    identical_programs = sum(old_by_id[ident][1] == new_by_id[ident][1] for ident in old_by_id)
    assert identical_programs == 128

    common = old_resources.keys() & new_resources.keys()
    assert len(common) == 355
    different = {ident: [index for index, (left, right) in enumerate(
        zip(old_resources[ident], new_resources[ident], strict=True)) if left != right]
        for ident in sorted(common) if old_resources[ident] != new_resources[ident]}
    assert set(different) == {241, 242}
    assert different == {241: [21], 242: [23, 330]}
    assert len(old_resources[241]) == len(new_resources[241]) == 3122
    assert len(old_resources[242]) == len(new_resources[242]) == 692
    assert sum(map(len, different.values())) == 3
    exclusive = new_resources.keys() - old_resources.keys()
    assert len(exclusive) == 2
    assert sorted(len(new_resources[ident]) for ident in exclusive) == [160, 564]

    for name in (b"Solar Lead", b"Piano & Strings", b"Warm Grand"):
        record = old_programs[name]
        other = new_programs[name]
        assert record == other
        wrong = next(value for key, value in new_programs.items() if key != name)
        assert record != wrong and record[1:] != other
        layers = blocks(record, sizes)
        assert layers != layers[::-1] and layers != blocks(other, sizes)[::-1]
        assert len(layers) == (3 if name == b"Warm Grand" else 4)

    references = []
    for primary_index, (name, record) in enumerate(old_programs.items(), 1):
        for layer, fields in enumerate(compact_layers(record, sizes, extended=True), 1):
            for field in (KEYMAP, SECONDARY):
                if fields.get(field) in different:
                    references.append({
                        "program": name.decode("ascii"),
                        "primary_index": primary_index,
                        "program_id": int.from_bytes(record[:2], "big"),
                        "layer": layer,
                        "field": field,
                        "id": fields[field],
                    })
    expected_reference = {
        "program": "Tripkit/Trashkit",
        "primary_index": 118,
        "program_id": 43126,
        "layer": 2,
        "field": "keymap_id_candidate",
        "id": 241,
    }
    assert references == [expected_reference]

    manifest_path = ROOT / "coordination" / "results" / "PC1X-163" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    artifact_rows = {item["path"]: item for item in manifest["artifacts"]}

    def check_artifact(path, local=False):
        key = str(path).replace(str(ROOT) + os.sep, "").replace(os.sep, "/") if not local else path
        item = artifact_rows[key]
        raw = (research / "PC1X-163" / Path(path).name).read_bytes() if local else Path(path).read_bytes()
        if not local:
            raw = raw.replace(b"\r\n", b"\n")
        assert len(raw) == item["bytes"] and sha(raw) == item["sha256"], key
        return raw

    summary = json.loads(check_artifact("%LOCALAPPDATA%/Pc1xResearch/PC1X-163/summary.json", local=True))
    check_artifact("%LOCALAPPDATA%/Pc1xResearch/PC1X-163/detail.json", local=True)
    report = check_artifact(ROOT / "coordination" / "results" / "PC1X-163" / "REPORT.md").decode("utf-8")
    reported = manifest["results"]["changed_resource_references"]
    local_reported = summary["changed_resource_references"]
    identity_ok = (reported == [expected_reference] and local_reported == [expected_reference]
                   and "ID numerico 118" not in report
                   and "Tripkit/Trashkit" in report and "0xA876" in report)

    print(json.dumps({
        "programs_identical": identical_programs,
        "resources_common": len(common),
        "resources_identical": len(common) - len(different),
        "resources_different": different,
        "exclusive_202_lengths": sorted(len(new_resources[ident]) for ident in exclusive),
        "controls": "3 known/holdout Programs and bounded resource comparisons reproduced",
        "expected_reference": expected_reference,
        "reported_reference": reported,
        "unambiguous_identity": identity_ok,
        "status": "PASS" if identity_ok else "FAIL_PROGRAM_IDENTITY_LABEL",
    }, indent=2))
    return 0 if identity_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
