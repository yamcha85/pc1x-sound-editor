import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from tools.inspect_pc1_resource import COHORTS, cohort_audit, inspect_resources, native_name_hint, swapped_word
from tools.sound_inspection_extended import KEYMAP, SECONDARY


def record(label):
    return b"\x94\x01\0\x10" + (len(label) + 3).to_bytes(2, "big") + label + b"\0"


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
