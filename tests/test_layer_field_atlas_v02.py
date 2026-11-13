import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
ATLAS=ROOT/"schemas"/"pc1x-layer-field-atlas-v0.2.json"
EVIDENCE=ROOT/"evidence"/"pc1x-next-cross-editor-2026-11-13.json"

class TestEvidenceTiersV02(unittest.TestCase):
    def test_three_tiers_for_each_field(self):
        atlas=json.loads(ATLAS.read_text(encoding="utf-8"))
        levels={"STAT_PC2","EDITOR_PC2","DEVICE_PC1X"}
        self.assertFalse(atlas["installation_ready"])
        self.assertEqual(atlas["schema_version"],"0.2")
        fields=atlas["fields"]
        self.assertEqual(len(fields),3)
        for field in fields:
            self.assertEqual({e["tier"] for e in field["evidence_levels"]},levels)

    def test_stereo_pair_absolute_offsets_and_no_premature_activation(self):
        atlas=json.loads(ATLAS.read_text(encoding="utf-8"))
        by_id={field["id"]:field for field in atlas["fields"]}
        self.assertEqual(by_id["keymap_id_candidate"]["absolute_offsets_per_layer"],
                         [[452,453],[684,685],[916,917],[1148,1149]])
        self.assertEqual(by_id["stereo_keymap_selector_b_candidate"]["absolute_offsets_per_layer"],
                         [[448,449],[680,681],[912,913],[1144,1145]])
        self.assertEqual(by_id["filter_coarse_candidate_unverified"]["absolute_offsets_per_layer"],
                         [[474],[706],[938],[1170]])
        self.assertEqual(atlas["stereo_status"]["stereo_enable_parameter_offset"],"unknown")
        self.assertEqual(atlas["stereo_status"]["orientation_left_vs_right"],"unknown")

    def test_pc1x_echo_only_for_confirmed_byte_pairs(self):
        ev=json.loads(EVIDENCE.read_text(encoding="utf-8"))
        self.assertFalse(ev["provenance"]["raw_pc1x_sysex_files_accessible_here"])
        self.assertEqual(ev["locally_completed_validation"]["status"],"passed_on_three_real_local_files")
        editor={x["id"]:x for x in ev["controlled_editor_observations"]}
        self.assertEqual(editor["pc2_filter_coarse_single_byte"]["changed_decoded_body_offsets"],[474])
        pairs=editor["pc2_stereo_keymaps_distinct_selectors"]["changed_distinct_candidate_fields"]
        self.assertEqual(pairs[1]["first_layer_offsets"],[448,449])
        self.assertEqual(pairs[1]["pc1x_echo_evidence"],"none; no PC1X test reported")
