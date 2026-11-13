import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))

from inspect_lfo_fields import load_reference, inspect_layer_lfos, verify_reference_metadata
from inspect_pc1x_program_layers import inspect_decoded_body
from profile_pc2_lfo_fields import extract_records, summarize

ATLAS=ROOT/"schemas"/"pc1x-layer-field-atlas-v0.7.json"


class TestLFOHandoffV07(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref=load_reference()
        cls.atlas=json.loads(ATLAS.read_text(encoding="utf-8"))

    def test_ten_controls_30_isolated_samples_and_ten_resets(self):
        ref=self.ref
        self.assertEqual(len(ref["controls"]),10)
        self.assertEqual(sum(len(x["variants"]) for x in ref["controls"]),30)
        self.assertEqual(ref["validation"]["accepted_exact_reference_resets"],10)
        self.assertEqual(ref["validation"]["accepted_total_body_files"],40)
        self.assertEqual([x["relative_layer_offset"] for x in ref["controls"]],
                         [48,49,50,51,52,56,57,58,59,60])
        audit=verify_reference_metadata()
        self.assertEqual(audit["controls"],10)
        self.assertTrue(audit["excluded_anomalous_lfo2_phase_reset"])
        self.assertFalse(audit["independent_raw_file_hash_verification"])

    def test_phase_and_two_sampled_rate_equations(self):
        for item in self.ref["controls"]:
            pts=[item["reference"],*item["variants"]]
            if item["kind"]=="degrees":
                self.assertEqual([x["display"] for x in pts],[0,90,180,270])
                self.assertEqual([x["raw"] for x in pts],[0,1,2,3])
            if item["kind"]=="hz":
                for x in pts:
                    expected=(x["raw"]/100) if x["raw"] in (0,1,4,11) else ((x["raw"]-26)/10)
                    self.assertAlmostEqual(x["display"],expected,places=9)

    def test_v07_atlas_has_correct_four_layer_offsets_and_tiers(self):
        atlas=self.atlas
        self.assertEqual(atlas["schema_version"],"0.7")
        self.assertFalse(atlas["installation_ready"])
        fields={x["id"]:x for x in atlas["fields"]}
        for ctrl in self.ref["controls"]:
            f=fields[ctrl["id"]+"_candidate"]
            off=ctrl["relative_layer_offset"]
            self.assertEqual(f["absolute_offsets_per_layer"],
                             [[290+i*232+off] for i in range(4)])
            self.assertEqual(f["pc2_manager_extracted_layer1_offset"],194+off)
            self.assertEqual({x["tier"] for x in f["evidence_levels"]},
                             {"STAT_PC2","EDITOR_PC2","DEVICE_PC1X"})
            self.assertFalse(f["pc1x_installation_tested"])
            self.assertFalse(f["general_codec_verified"])

    def test_read_only_inspection_and_unknown_code(self):
        data=bytearray(1218)
        for layer in range(4):
            start=290+232*layer
            for entry in self.ref["controls"]:
                data[start+entry["relative_layer_offset"]]=entry["reference"]["raw"]
        groups=inspect_layer_lfos(bytes(data),0)["candidate_lfo_blocks"]
        self.assertEqual(len(groups["LFO1"]),5)
        self.assertEqual(len(groups["LFO2"]),5)
        self.assertEqual([x["absolute_decoded_offset"] for x in groups["LFO1"]],
                         [338,339,340,341,342])
        self.assertEqual([x["absolute_decoded_offset"] for x in groups["LFO2"]],
                         [346,347,348,349,350])
        self.assertTrue(all(x["sample_matched"] for entries in groups.values() for x in entries))
        data[339]=0xCA  # Unsampled rate, must not invent Hz
        probe=inspect_layer_lfos(bytes(data),0)["candidate_lfo_blocks"]["LFO1"][1]
        self.assertIsNone(probe["pc2_editor_display_if_exact_sample"])
        self.assertFalse(probe["sample_matched"])
        wrapped=inspect_decoded_body(bytes(data))
        self.assertEqual(wrapped["layers"][3]["lfo1_lfo2_candidates_v07"]["layer_number"],4)
        self.assertFalse(wrapped["layers"][0]["lfo1_lfo2_candidates_v07"]
                         ["pc1x_hardware_write_echo_verified"])

    def test_synthetic_official_pc2_distribution(self):
        data=bytearray(290+2*232)
        for i in range(2):
            start=290+i*232
            for ctrl in self.ref["controls"]:
                data[start+ctrl["relative_layer_offset"]]=ctrl["reference"]["raw"]
            data[start+72]=i
        data[290+56]=0
        data[290+58]=0
        data[522+56]=1
        data[522+58]=2
        rows=extract_records([{"name":"Synthetic","data":bytes(data)}],self.ref)
        report=summarize(rows,self.ref)
        self.assertEqual(report["layer_records"],2)
        self.assertEqual(report["groups_distance_bytes"],8)
        self.assertEqual(len(report["fields"]),10)
        self.assertEqual(report["raw_combinations"]["lfo2_rate_control_00_and_max_rate_00"],1)
        self.assertEqual(report["raw_combinations"]["lfo2_rate_control_00_and_max_rate_nonzero"],0)
        self.assertEqual(report["raw_combinations"]["lfo2_rate_control_nonzero_and_max_rate_00"],0)

    def test_invalid_sizes_rejected(self):
        self.assertEqual(extract_records([{"name":"Other","data":bytes(1306)}],self.ref),[])
        with self.assertRaises(ValueError):
            summarize([],self.ref)
        with self.assertRaises(ValueError):
            inspect_layer_lfos(bytes(15),0)
        with self.assertRaises(ValueError):
            inspect_layer_lfos(bytes(1218),4)


if __name__=="__main__":
    unittest.main()
