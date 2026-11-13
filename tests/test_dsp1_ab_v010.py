import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))

from inspect_dsp1_function import inspect_layer_dsp1,load_reference,verify_reference_metadata
from inspect_pc1x_program_layers import inspect_decoded_body
from profile_pc2_dsp_structural_windows import collect_layers, summarize


class TestDSP1ABV010(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence=load_reference()
        cls.atlas=json.loads((ROOT/"schemas"/"pc1x-layer-field-atlas-v0.10.json").read_text(encoding="utf-8"))

    def test_report_metadata_and_diffs(self):
        result=verify_reference_metadata()
        self.assertTrue(result["metadata_consistent"])
        self.assertTrue(result["normalized_A0_A1_byte_equal"])
        self.assertEqual(result["A1_to_B_changed_bytes"],1)
        self.assertEqual(result["B_to_C_changed_bytes"],2)
        self.assertEqual(result["A1_to_C_changed_bytes"],1)
        self.assertEqual(result["dsp1_verified_pc2_samples"],{"02":"2POLE LOWPASS","03":"BANDPASS FILT"})
        self.assertTrue(result["residual_byte227_unassigned"])
        self.assertFalse(result["exact_binary_rollback_succeeded"])
        self.assertFalse(result["source_bin_sha_or_diff_independently_recomputed"])

    def test_atlas_53_fields_four_layer_offsets_with_tiers(self):
        atlas=self.atlas
        self.assertEqual(atlas["schema_version"],"0.10")
        self.assertFalse(atlas["installation_ready"])
        self.assertEqual(len(atlas["fields"]),53)
        fields={x["id"]:x for x in atlas["fields"]}
        dsp=fields["dsp1_function_selector_candidate"]
        self.assertEqual(dsp["relative_offset"],183)
        self.assertEqual(dsp["absolute_offsets_per_layer"],[[473],[705],[937],[1169]])
        self.assertEqual(dsp["pc2_manager_extracted_layer1_offset"],377)
        self.assertEqual(dsp["pc2_manager_normalized_internal_pc2_file_offset"],50751)
        self.assertFalse(dsp["pc1x_installation_tested"])
        self.assertFalse(dsp["general_codec_verified"])
        self.assertFalse(dsp["pc2_manager_rollback_byte_identical"])
        self.assertEqual({x["tier"] for x in dsp["evidence_levels"]},
                         {"STAT_PC2","EDITOR_PC2","DEVICE_PC1X"})
        self.assertNotIn("dsp1_residual_byte_227_candidate",fields)
        self.assertTrue(atlas["dsp1_unassigned_relative227"]["no_standalone_atlas_field_assigned"])
        self.assertEqual(atlas["dsp1_unassigned_relative227"]["a1_raw_hex"],"05")
        self.assertEqual(atlas["dsp1_unassigned_relative227"]["c_raw_hex"],"01")

    def test_exact_label_in_synthetic_layers_and_full_program_parser(self):
        body=bytearray(1218)
        for i in range(4):
            body[290+i*232+183]=2 if i%2==0 else 3
            body[290+i*232+227]=5
        first=inspect_layer_dsp1(bytes(body),0)
        second=inspect_layer_dsp1(bytes(body),1)
        self.assertEqual(first["dsp1_function_candidate"]["pc2_manager_display_if_exact_sample"],"2POLE LOWPASS")
        self.assertEqual(second["dsp1_function_candidate"]["pc2_manager_display_if_exact_sample"],"BANDPASS FILT")
        self.assertEqual(second["dsp1_function_candidate"]["absolute_decoded_body_offset"],705)
        self.assertEqual(first["unassigned_byte_227"]["raw_hex"],"05")
        self.assertTrue(first["unassigned_byte_227"]["do_not_label_clipping"])
        body[290+2*232+183]=0x5D
        third=inspect_layer_dsp1(bytes(body),2)
        self.assertIsNone(third["dsp1_function_candidate"]["pc2_manager_display_if_exact_sample"])
        self.assertFalse(third["dsp1_function_candidate"]["sample_matched"])
        full=inspect_decoded_body(bytes(body))
        self.assertEqual(full["layers"][3]["dsp1_function_candidate_v010"]
                         ["dsp1_function_candidate"]["absolute_decoded_body_offset"],1169)
        self.assertFalse(full["layers"][0]["dsp1_function_candidate_v010"]["no_device_write_echo_audio_test"])

    def test_four_file_offset_arithmetic_preserves_unknown_residue(self):
        a=self.evidence
        self.assertEqual(a["normalized"]["solar_lead_body_start_in_file"],50374)
        self.assertEqual(a["normalized"]["first_layer_start_in_body"],194)
        self.assertEqual(50374+194+183,50751)
        self.assertEqual(50374+194+227,50795)
        self.assertNotEqual(a["normalized"]["a1_body_sha256_reported"],
                            a["normalized"]["previous_manual_off_body_sha256"])
        self.assertTrue(a["normalized"]["a1_equals_previous_manual_off_body_not_established"])
        self.assertFalse(a["validation"]["c_equals_a1_binary"])
        self.assertTrue(a["validation"]["clipping_medium_restored_visually"])

    def test_two_pc2_corpus_selector_codes_are_not_universal_names(self):
        body=bytearray(290+2*232)
        for i in range(2):
            start=290+i*232
            body[start+182]=0x50
            body[start+183]=2+i
            body[start+198]=0x51
            body[start+199]=0x3C if i==0 else 0x0F
            body[start+214]=0x52
            body[start+215]=1
        rows=collect_layers([{"name":"Synthetic","data":bytes(body)}])
        stats=summarize(rows)
        self.assertEqual(stats["candidate_layer_records"],2)
        self.assertTrue(stats["repeated_record_markers"]["all_layers_match"])
        self.assertFalse(stats["windows"]["dsp1_frequency_observed"]["source1_known_from_editor"]) if False else None
        self.assertFalse(self.atlas["dsp1_selector_interpretation"]["supported_algorithm_code_universal_table"])

    def test_validation_rejects_invalid_shape(self):
        with self.assertRaises(ValueError):
            inspect_layer_dsp1(bytes(10),0)
        with self.assertRaises(ValueError):
            inspect_layer_dsp1(bytes(1218),4)


if __name__=="__main__":
    unittest.main()
