import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from tools.inspect_pc1_resource import (COHORTS, cohort_audit, inspect_resources, native_name_hint,
                                        resource_directory, split_resource, swapped_word)
from tools.sound_inspection_extended import KEYMAP, SECONDARY


def record(label, payload=b""):
    remainder = b"\0" + (b"\0" if (7 + len(label)) % 2 else b"")
    header_size = 2 + len(label) + len(remainder)
    length = 4 + header_size + len(payload)
    if length % 2:
        raise ValueError("synthetic record must have an even length")
    return b"\x94\x01" + length.to_bytes(2, "big") + header_size.to_bytes(2, "big") + label + remainder + payload


class ResourceInspectionTest(unittest.TestCase):
    def test_header_validates_bounds_and_separates_labels_from_content(self):
        self.assertEqual(native_name_hint(record(b"Grand")), ["piano"])
        self.assertIsNone(native_name_hint(record(b"\xff")))
        self.assertIsNone(native_name_hint(record(b"Grand")[:-1]))
        program = {"program": "Synthetic", "format": "fixture", "os": "2.02", "layers": [
            {"layer": 1, "fields": {KEYMAP: {"raw": {"value": 1}}, SECONDARY: {"raw": {"value": 2}}}},
        ]}
        row, = inspect_resources(program, {1: record(b"Grand")})["layers"]
        self.assertEqual((row["directory_record_id"], row["semantic_class"], row["sample_content"]),
                         (1, "correlation", "UNKNOWN"))
        self.assertEqual(swapped_word(0x0123), 0x2301)

    def test_split_resource_separates_name_and_payload_fail_closed(self):
        short = record(b"A", b"payload!")
        longer = record(b"Long", b"payload!")
        for fixture, name in ((short, b"A"), (longer, b"Long")):
            parts = split_resource(fixture)
            self.assertEqual(parts["name"], name)
            self.assertTrue(parts["header_remainder"].startswith(b"\0"))
            self.assertEqual(parts["payload"], b"payload!")
            self.assertEqual(parts["payload_start"], len(fixture) - len(b"payload!"))
        bad_boundary = bytearray(short)
        bad_boundary[4:6] = (len(short) + 1).to_bytes(2, "big")
        shifted_boundary = bytearray(short)
        shifted_boundary[4:6] = (3).to_bytes(2, "big")
        missing_nul = bytearray(record(b"Grand"))
        missing_nul[11:] = b"X" * (len(missing_nul) - 11)
        for fixture in (record(b"Grand")[:-1], record(b"\xff"), bytes(missing_nul),
                        bytes(bad_boundary), bytes(shifted_boundary), b""):
            with self.assertRaises(ValueError):
                split_resource(fixture)

    def test_duplicate_resource_id_is_rejected(self):
        fixture = record(b"Grand")
        row = {"family": 133, "ident": 1, "size": len(fixture), "address": 65536}
        provenance = {"details": {"native_loader": {"factory_objects": [row, row]}}}
        with patch("tools.inspect_pc1_resource.verify_provenance", return_value=provenance):
            with self.assertRaisesRegex(ValueError, "ambiguous"):
                resource_directory(fixture, b"synthetic")

    def test_reserved_cross_group_overlap_fails(self):
        profiles = {}
        for group, (training, held) in COHORTS.items():
            main = 1 if group == "piano" else 2
            for name in (*training, held):
                ident = 1 if name == held else main
                profiles[name] = {"layers": [{"directory_record_id": ident, "keymap_candidate": ident,
                    "secondary_candidate": 3, "name_like_header": False, "name_category_hints": []}]}
        result = cohort_audit(profiles, {1: b"", 2: b"", 3: b""})["held_out"]
        self.assertTrue(result["main"]["piano"]["prediction_met"])
        self.assertFalse(result["main"]["organ"]["prediction_met"])
        self.assertEqual(result["main"]["organ"]["wrong_program_group"], 1)
        self.assertFalse(result["secondary"]["piano"]["prediction_met"])

    def test_cli_fails_closed_for_unavailable_inputs(self):
        proc = subprocess.run([sys.executable, str(ROOT / "tools/inspect_pc1_resource.py"),
                               "missing.bin", "--provenance", "missing.json", "--audit"],
                              capture_output=True, check=False)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, b"")
