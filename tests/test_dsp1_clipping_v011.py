import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))

from inspect_dsp1_clipping_v011 import inspect_layer_dsp1_clipping,load_experiment,verify_experiment_metadata
from inspect_pc1x_program_layers import inspect_decoded_body
from profile_pc2_dsp1_clipping_pairs import collect_layers,summarize


class TestDSP1ClippingV011(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence=load_experiment()
        cls.atlas=json.loads((ROOT/"schemas"/"pc1x-layer-field-atlas-v0.11.json").read_text(encoding="utf-8"))

    def test_four_file_hashes_diffs_and_reversible_clipping(self):
        v=verify_experiment_metadata()
        self.assertTrue(v["metadata_consistent"])
        self.assertTrue(v["byte_identical_clipping_restore"])
        self.assertTrue(v["third_function_notch_two_byte_diff"])
        self.assertFalse(v["source_binary_hashes_or_diffs_independently_recomputed"])
        self.assertEqual(v["raw01_semantics"],"unknown")
        files={p["id"]:p["sha256"] for p in self.evidence["normalized"]["files"]}
        self.assertEqual(files["A1"],files["E"])
        self.assertNotEqual(files["A1"],files["F"])
        self.assertTrue(self.evidence["observed"]["clipping_related_byte"]
                        ["second_state_from_previous_C"]["ui_clipping"]=="Medium")

    def test_atlas_has_54_fields_with_three_dsp1_samples_and_2_contextual_clipping_samples(self):
        a=self.atlas
        self.assertEqual(a["schema_version"],"0.11")
        self.assertEqual(len(a["fields"]),54)
        self.assertFalse(a["installation_ready"])
        fields={x["id"]:x for x in a["fields"]}
        dsp=fields["dsp1_function_selector_candidate"]
        self.assertEqual([p["hex"] for p in dsp["pc2_manager_sampled_values"]],["02","03","04"])
        clip=fields["dsp1_clipping_related_byte_candidate"]
        self.assertEqual(clip["relative_offset"],227)
        self.assertEqual(clip["absolute_offsets_per_layer"],[[517],[749],[981],[1213]])
        self.assertEqual(clip["pc2_manager_extracted_layer1_offset"],421)
        self.assertEqual(clip["pc2_manager_normalized_internal_pc2_file_offset"],50795)
        self.assertEqual({t["tier"] for t in clip["evidence_levels"]},
                         {"STAT_PC2","EDITOR_PC2","DEVICE_PC1X"})
        self.assertFalse(clip["general_codec_verified"])
        self.assertFalse(clip["pc1x_installation_tested"])
        self.assertEqual({x["conditional_on"]["dsp1_hex"] for x in clip["pc2_editor_sampled_values"]},{"02"})
        self.assertFalse(a["dsp1_clipping_related_relative227"]["raw_01_meaning_verified"])
        self.assertNotIn("dsp1_unassigned_relative227",a)
        self.assertFalse(a["dsp1_rollback_2026_11_13_historical"]["a1_to_c_exact_rollback"])

    def test_context_sensitive_readonly_decoding(self):
        body=bytearray(1218)
        for i in range(4):
            off=290+i*232
            body[off+183]=[2,2,4,3][i]
            body[off+227]=[5,6,1,5][i]
        row1=inspect_layer_dsp1_clipping(bytes(body),0)
        row2=inspect_layer_dsp1_clipping(bytes(body),1)
        row3=inspect_layer_dsp1_clipping(bytes(body),2)
        row4=inspect_layer_dsp1_clipping(bytes(body),3)
        self.assertEqual(row1["clipping_related_candidate"]["pc2_editor_display_if_exact_lowpass_sample"],"Medium")
        self.assertEqual(row2["clipping_related_candidate"]["pc2_editor_display_if_exact_lowpass_sample"],"None")
        self.assertEqual(row3["dsp1_function_candidate"]["pc2_editor_display_if_exact_sample"],"NOTCH FILTER")
        self.assertIsNone(row3["clipping_related_candidate"]["pc2_editor_display_if_exact_lowpass_sample"])
        self.assertIsNone(row4["clipping_related_candidate"]["pc2_editor_display_if_exact_lowpass_sample"])
        self.assertTrue(row3["clipping_related_candidate"]["raw_01_meaning_unresolved"])
        body[290+227]=1
        unknown=inspect_layer_dsp1_clipping(bytes(body),0)
        self.assertIsNone(unknown["clipping_related_candidate"]["pc2_editor_display_if_exact_lowpass_sample"])
        body[290+2*232+183]=0xAA
        untested=inspect_layer_dsp1_clipping(bytes(body),2)
        self.assertIsNone(untested["dsp1_function_candidate"]["pc2_editor_display_if_exact_sample"])
        body[290+227]=5
        all_fields=inspect_decoded_body(bytes(body))
        self.assertEqual(all_fields["layers"][3]["dsp1_function_clipping_candidates_v011"]
                         ["clipping_related_candidate"]["absolute_decoded_offset"],1213)

    def test_synthetic_gm_pairs_are_raw_statistics_not_clipping_labels(self):
        body=bytearray(290+3*232)
        pairs=[(2,5),(2,6),(4,1)]
        for i,(dsp,clip) in enumerate(pairs):
            off=290+i*232
            body[off+183]=dsp
            body[off+227]=clip
        rows=collect_layers([{"name":"Synthetic","data":bytes(body)}])
        stats=summarize(rows)
        self.assertEqual(stats["layer_records"],3)
        self.assertEqual(stats["distinct_dsp1_raw"],2)
        self.assertEqual(stats["distinct_rel227_raw"],3)
        self.assertEqual(stats["samples_conditional_on_dsp1_raw"]["02"]["layer_records"],2)
        self.assertEqual(stats["samples_conditional_on_dsp1_raw"]["02"]["counts_rel227_raw_05"],1)
        self.assertEqual(stats["samples_conditional_on_dsp1_raw"]["04"]["counts_rel227_raw_01"],1)
        self.assertTrue(any("NOT" in s or "not" in s for s in stats["notes"]))

    def test_invalid_layer_or_missing_official_rows(self):
        with self.assertRaises(ValueError):
            inspect_layer_dsp1_clipping(bytes(20),0)
        with self.assertRaises(ValueError):
            inspect_layer_dsp1_clipping(bytes(1218),4)
        self.assertEqual(collect_layers([{"name":"x","data":bytes(1306)}]),[])
        with self.assertRaises(ValueError):
            summarize([])


if __name__=="__main__":
    unittest.main()
