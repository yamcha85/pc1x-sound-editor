"""PC1X-019: validate 56-row evidence matrix and deny-all editing policy."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MATRIX = ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json"
ATLAS = ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json"

class TestEditEvidenceMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MATRIX.read_text(encoding="utf-8"))
        cls.atlas = json.loads(ATLAS.read_text(encoding="utf-8"))

    def test_exact_set_of_56_candidates_and_all_edit_blocked(self):
        rows = self.data["fields"]
        self.assertEqual(len(rows), len(self.atlas["fields"]))
        self.assertEqual(len(rows), 56)
        self.assertEqual([x["id"] for x in rows], [x["id"] for x in self.atlas["fields"]])
        self.assertEqual(self.data["general_android_write_allowlist"], [])
        self.assertFalse(any(x["edit_allowed_in_android_general"] for x in rows))
        self.assertTrue(all(x["editing_status"] == "blocked" for x in rows))
        self.assertTrue(all(x["valid_write_range"].startswith("NOT ESTABLISHED") for x in rows))

    def test_decoded_and_packed_offsets_never_confused(self):
        for field, ref in zip(self.data["fields"], self.atlas["fields"]):
            self.assertEqual(field["layer_relative_offset"], ref["relative_offset"])
            self.assertEqual(field["decoded_width_bytes"], ref["width_bytes"])
            self.assertEqual(len(field["projected_offsets"]), 4)
            for i, span in enumerate(field["projected_offsets"]):
                low = 290 + 232 * i + ref["relative_offset"]
                high = low + ref["width_bytes"] - 1
                self.assertEqual(span["decoded_body_bytes"], [low, high])
                self.assertEqual(span["packed_data_relative_bytes"], [8*low//7, (8*(high+1)-1)//7])
                self.assertEqual(span["frame_bytes_if_payload_starts_at_25"],
                                 [25 + 8*low//7, 25 + (8*(high+1)-1)//7])
                self.assertEqual(ref["absolute_offsets_per_layer"][i], list(range(low, high+1)))
                self.assertLess(high, 1218)

    def test_only_two_external_device_echo_reports_no_universal_label(self):
        device = {x["id"]: x["reported_device_ab"] for x in self.data["fields"] if x["reported_device_ab"]}
        self.assertEqual(set(device), {"keymap_id_candidate", "filter_coarse_candidate_unverified"})
        self.assertEqual((device["keymap_id_candidate"]["offset"],device["keymap_id_candidate"]["before"],
                          device["keymap_id_candidate"]["after"]), (453, "AE", "B1"))
        self.assertEqual((device["filter_coarse_candidate_unverified"]["offset"],
                          device["filter_coarse_candidate_unverified"]["before"],
                          device["filter_coarse_candidate_unverified"]["after"]), (474, "F4", "00"))
        self.assertTrue(all(not x["source_file_available_in_repo"] for x in device.values()))
        self.assertTrue(all(not x["edit_allowed_in_android_general"] for x in self.data["fields"]))

    def test_ui_preview_message_is_computed_from_actual_compare(self):
        src = (ROOT / "android/app/src/main/java/it/giuseppe/pc1xcontrol/ui/OfflineEditPreview.kt").read_text(encoding="utf-8")
        self.assertIn("if (preview.checksumMatches)", src)
        self.assertIn("preview.differences.isEmpty()", src)
        self.assertNotIn('Text("Original / draft: identical · no changes · observed checksum matches"', src)
        self.assertIn("enabled = false", src)

if __name__ == "__main__":
    unittest.main()
