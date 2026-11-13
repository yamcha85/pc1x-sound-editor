import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))

from inspect_modulation_fields import load_reference, inspect_layer_modulation, verify_reference_metadata
from inspect_pc1x_program_layers import inspect_decoded_body
from profile_pc2_modulation_fields import extract_records, summarize

ATLAS=ROOT/"schemas"/"pc1x-layer-field-atlas-v0.8.json"


class TestModulationHandoffV08(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference=load_reference()
        cls.atlas=json.loads(ATLAS.read_text(encoding="utf-8"))

    def test_27_variants_9_baselines_and_one_intermediate(self):
        ref=self.reference
        controls=ref["controls"]
        self.assertEqual(len(controls),9)
        self.assertEqual(sum(len(x["isolated_variants"]) for x in controls),27)
        self.assertEqual(ref["verification"]["accepted_exact_baseline_resets"],9)
        self.assertEqual(ref["verification"]["screenshot_count_reported"],37)
        self.assertEqual({x["relative_layer_offset"] for x in controls},
                         {39,40,41,172,173,188,189,220,221})
        summary=verify_reference_metadata()
        self.assertTrue(summary["metadata_consistent"])
        self.assertFalse(summary["source_body_and_manifest_hashes_independently_verified_here"])
        item=next(x for x in controls if x["id"]=="filter_source1_depth")
        self.assertEqual(item["baseline_key"],"lfo1_selected")
        self.assertEqual(item["isolated_diff_from_selected_baseline"],1)
        self.assertEqual(item["isolated_diff_from_original"],2)

    def test_sampled_amp_signed8_and_pitch_cents(self):
        controls={x["id"]:x for x in self.reference["controls"]}
        amp=[controls["amp_source1_depth"]["original_value"],
             *controls["amp_source1_depth"]["isolated_variants"]]
        self.assertEqual([x["raw"] for x in amp],[251,252,255,6])
        self.assertEqual([x["label"] for x in amp],[-5,-4,-1,6])
        pitch=[controls["pitch_source1_depth"]["original_value"],
               *controls["pitch_source1_depth"]["isolated_variants"]]
        self.assertEqual([x["raw"] for x in pitch],[0,1,4,11])
        self.assertEqual([x["label"] for x in pitch],[0,1,4,11])
        depth=[controls["filter_source1_depth"]["original_value"],
               *controls["filter_source1_depth"]["isolated_variants"]]
        self.assertEqual([x["raw"] for x in depth],[211,212,215,222])
        self.assertEqual([x["label"] for x in depth],[-1700,-1600,-1300,-600])

    def test_v08_offsets_for_four_layers_and_evidence_tiers(self):
        self.assertEqual(self.atlas["schema_version"],"0.8")
        self.assertFalse(self.atlas["installation_ready"])
        fields={x["id"]:x for x in self.atlas["fields"]}
        for ctrl in self.reference["controls"]:
            layer_rel=ctrl["relative_layer_offset"]
            item=fields[ctrl["id"]+"_candidate"]
            self.assertEqual(item["absolute_offsets_per_layer"],
                             [[290+i*232+layer_rel] for i in range(4)])
            self.assertEqual(item["pc2_manager_extracted_layer1_offset"],194+layer_rel)
            self.assertEqual({x["tier"] for x in item["evidence_levels"]},
                             {"STAT_PC2","EDITOR_PC2","DEVICE_PC1X"})
            self.assertFalse(item["pc1x_installation_tested"])
        self.assertFalse(self.atlas["modulation_interpretation"]
                         ["complete_pc2_manager_lfo1_to_filter_connection"]
                         ["actual_pc1x_dsp_modulation_tested"])

    def test_intermediate_lfo1_to_filter_route_and_label_context(self):
        body=bytearray(1218)
        for i in range(4):
            start=290+i*232
            for item in self.reference["controls"]:
                body[start+item["relative_layer_offset"]]=item["original_value"]["raw"]
        start=290
        body[start+188]=114  # LFO1 selected
        body[start+189]=212  # Sampled with LFO1 intermediate baseline, -1600ct
        report=inspect_layer_modulation(bytes(body),0)
        route=report["filter_lfo1_to_frequency_route_observed_in_pc2_editor"]
        self.assertTrue(route["source1_is_lfo1_on_this_body"])
        self.assertEqual(route["source1_byte_offset"],478)
        self.assertEqual(route["depth_byte_offset"],479)
        self.assertEqual(route["pc2_editor_depth_sample_when_lfo1_selected"],-1600)
        self.assertFalse(route["standalone_destination_id_found"])
        self.assertFalse(route["pc1x_audio_modulation_verified"])
        wrapped=inspect_decoded_body(bytes(body))
        self.assertEqual(wrapped["layers"][0]["modulation_source1_depth_fun1_candidates_v08"]
                         ["filter_lfo1_to_frequency_route_observed_in_pc2_editor"]
                         ["source1_raw_hex"],"72")
        self.assertEqual(wrapped["layers"][3]["modulation_source1_depth_fun1_candidates_v08"]["layer_number"],4)
        # With ENV2 source selected, a synthetic -1600ct code is NOT an observed
        # editor pair; do not assert the display label from the LFO1 baseline.
        body[start+188]=121
        other=inspect_layer_modulation(bytes(body),0)
        self.assertIsNone(other["filter_lfo1_to_frequency_route_observed_in_pc2_editor"]
                          ["pc2_editor_depth_sample_when_lfo1_selected"])
        row=next(x for x in other["modulation_candidates"]["Filter DSP1"]
                 if x["id"]=="filter_source1_depth")
        self.assertIsNone(row["editor_label_if_exact_sample"])

    def test_unobserved_code_not_converted(self):
        body=bytearray(1218)
        body[290+188]=114
        body[290+189]=213 # D5 unknown: no generic cents extrapolation
        r=inspect_layer_modulation(bytes(body),0)
        self.assertIsNone(r["filter_lfo1_to_frequency_route_observed_in_pc2_editor"]
                          ["pc2_editor_depth_sample_when_lfo1_selected"])
        body[290+220]=0x88
        r=inspect_layer_modulation(bytes(body),0)
        amp_src=next(x for x in r["modulation_candidates"]["Final Amp"]
                     if x["id"]=="amp_source1")
        self.assertFalse(amp_src["sample_matched_with_required_baseline"])

    def test_independent_corpus_synthetic(self):
        body=bytearray(290+2*232)
        for i in range(2):
            base=290+i*232
            for control in self.reference["controls"]:
                body[base+control["relative_layer_offset"]]=control["original_value"]["raw"]
            body[base+72]=i
        body[290+188]=114
        body[290+189]=211
        rows=extract_records([{"name":"Synthetic","data":bytes(body)}],self.reference)
        stats=summarize(rows,self.reference)
        self.assertEqual(stats["layers"],2)
        self.assertEqual(len(stats["field_histograms"]),9)
        self.assertEqual(stats["source1_filter_LFO1"]["layers_using_code"],1)
        self.assertEqual(stats["source1_filter_LFO1"]["distinct_depth_raw"],1)
        self.assertEqual(stats["controls_zero_cooccurrence"]
                         ["pitch_source1_zero_depth1_zero"],2)

    def test_reject_invalid_shapes(self):
        self.assertEqual(extract_records([{"name":"Not layer record","data":bytes(1306)}],
                                         self.reference),[])
        with self.assertRaises(ValueError):
            summarize([],self.reference)
        with self.assertRaises(ValueError):
            inspect_layer_modulation(bytes(15),0)
        with self.assertRaises(ValueError):
            inspect_layer_modulation(bytes(1218),4)


if __name__=="__main__":
    unittest.main()
