#!/usr/bin/env python3
"""Independent read-only PC1X-161 review; fail while the identity gap remains."""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from tools.assess_sound_feasibility import assess  # noqa: E402
from tools.inspect_sound import (  # noqa: E402
    FACTORY,
    FACTORY_101_SHA256,
    catalog_fields,
    profile,
)
from tools.pc1x_discovery.engine import strict_load  # noqa: E402
from tools.plan_sound_recipe import BriefError  # noqa: E402


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def document(program, version):
    return {
        "schema_version": f"pc1x-sound-inspection/{version}",
        "editing_authorized": False,
        "program": program,
        "comparison": None,
    }


def main():
    research = Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
    output = research / "PC1X-161"
    image = research / "PC1X-153" / "firmware.bin"
    provenance = research / "PC1X-064" / "object-provenance-final.json"
    original_hash = hashlib.sha256(image.read_bytes()).hexdigest()
    assert original_hash == FACTORY_101_SHA256

    validators = {
        version: Draft202012Validator(strict_load(
            ROOT / "schemas" / f"pc1x-sound-inspection-v{version}.schema.json"
        ))
        for version in (1, 2)
    }
    programs = {
        "Solar Lead": ("Solar-Lead.json", 4),
        "Piano & Strings": ("Piano-and-Strings.json", 4),
        "Warm Grand": ("Warm-Grand.json", 3),
    }
    for name, (filename, layer_count) in programs.items():
        generated = document(profile(
            image, name, provenance, catalog_fields(extended=True), extended=True
        ), 2)
        validators[2].validate(generated)
        assert generated == load(output / filename)
        assert len(generated["program"]["layers"]) == layer_count
        assert all(
            prediction["status"] == "unknown"
            for layer in generated["program"]["layers"]
            for prediction in layer["predictions"].values()
        )
        basic = document(profile(image, name, provenance, catalog_fields()), 1)
        validators[1].validate(basic)

    solar = load(output / "Solar-Lead.json")
    piano = load(output / "Piano-and-Strings.json")
    brief = load(output / "brief-101.json")
    atlas = strict_load(ROOT / "schemas" / "pc1x-layer-field-atlas-v0.14.json")
    assessment = assess(brief, [solar, piano], atlas, validators[2])
    assert assessment == load(output / "assessment.json")
    assert len(assessment["proposal"]) == 4
    assert len(assessment["requirements_ordered"]) == 6
    assert not any(row["authorized"] for row in assessment["proposal"])

    def rejected(candidate):
        try:
            assess(brief, [candidate, piano], atlas, validators[2])
        except BriefError:
            return True
        return False

    bad_hash = copy.deepcopy(solar)
    bad_hash["program"]["input_sha256"] = "0" * 64
    assert rejected(bad_hash)
    bad_os = copy.deepcopy(solar)
    bad_os["program"]["os"] = "2.02"
    assert rejected(bad_os)

    cross_label = copy.deepcopy(solar)
    cross_label["program"]["format"] = FACTORY
    for layer in cross_label["program"]["layers"]:
        for field in layer["fields"].values():
            field["context"]["format"] = FACTORY
    validators[2].validate(cross_label)
    cross_label_accepted = not rejected(cross_label)

    temp_parent = Path(os.environ["LOCALAPPDATA"]) / "Temp" / "opencode"
    temp_parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=temp_parent) as temp:
        altered = bytearray(image.read_bytes())
        altered[100] ^= 1
        altered_path = Path(temp) / "altered.bin"
        altered_path.write_bytes(altered)
        try:
            profile(altered_path, "Solar Lead", provenance, catalog_fields(extended=True), extended=True)
        except ValueError:
            pass
        else:
            raise AssertionError("altered OS 1.01 image accepted")

    image_202 = research / "PC1X-063" / "firmware.bin"
    for name, filename in (("Solar Lead", "factory-81.json"),
                           ("Piano & Strings", "factory-16.json")):
        generated = document(profile(
            image_202, name, provenance, catalog_fields(extended=True), extended=True
        ), 2)
        validators[2].validate(generated)
        assert generated == load(research / "PC1X-144" / filename)

    assert hashlib.sha256(image.read_bytes()).hexdigest() == original_hash
    print(json.dumps({
        "profiles_v1_v2_regenerated": len(programs),
        "planner_exact": True,
        "authorized_operations": 0,
        "bad_hash_rejected": True,
        "bad_os_rejected": True,
        "altered_image_rejected": True,
        "os202_profiles_regenerated": 2,
        "os101_relabelled_as_os202_format_accepted": cross_label_accepted,
        "status": "FAIL_IDENTITY_GAP" if cross_label_accepted else "PASS",
    }, indent=2))
    return 1 if cross_label_accepted else 0


if __name__ == "__main__":
    raise SystemExit(main())
