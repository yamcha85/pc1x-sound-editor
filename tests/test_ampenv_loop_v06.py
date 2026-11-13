import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))

from inspect_ampenv_loop import decode_ampenv_loop_byte, inspect_layer_loop, verify_reference_metadata
from inspect_ampenv_segments import inspect_layer_segments
from inspect_pc1x_program_layers import inspect_decoded_body
from profile_pc2_ampenv_loop import extract_records, summarize

ATLAS=ROOT/"schemas"/"pc1x-layer-field-atlas-v0.6.json"
EVIDENCE=ROOT/"evidence"/"pc1x-next-ampenv-loop-2026-11-13.json"


class TestAmpenvLoopCandidateV06(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas=json.loads(ATLAS.read_text(encoding="utf-8"))
        cls.evidence=json.loads(EVIDENCE.read_text(encoding="utf-8"))

    def test_selector_values_and_count_samples(self):
        for item in self.evidence["loop_selector"]["editor_controls"]:
            decoded=decode_ampenv_loop_byte(item["raw"])
            self.assertEqual(decoded["loop_label_if_sampled"],item["label"])
            self.assertEqual(decoded["counter_label_if_sampled"],"Inf")
            self.assertTrue(decoded["complete_byte_observed_in_pc2_editor"])
        for item in self.evidence["loop_counter"]["editor_controls"]:
            decoded=decode_ampenv_loop_byte(item["raw"])
            self.assertEqual(decoded["counter_label_if_sampled"],item["label"])
            self.assertEqual(decoded["loop_label_if_sampled"],"Off")

    def test_combination_and_unknowns(self):
        combo=decode_ampenv_loop_byte(0x13)
        self.assertEqual(combo["loop_label_if_sampled"],"Seg3F")
        self.assertEqual(combo["counter_label_if_sampled"],"2x")
        self.assertTrue(combo["complete_byte_observed_in_pc2_editor"])
        self.assertEqual(combo["sampled_code_status"],"observed-full-byte")
        never_tested_combination=decode_ampenv_loop_byte(0x1B)
        self.assertFalse(never_tested_combination["complete_byte_observed_in_pc2_editor"])
        self.assertTrue(never_tested_combination["labels_inferred_from_components_only"])
        unknown_selector=decode_ampenv_loop_byte(0x04)
        self.assertIsNone(unknown_selector["loop_label_if_sampled"])
        self.assertTrue(unknown_selector["loop_code_04_unassigned"])
        self.assertEqual(unknown_selector["sampled_code_status"],"unknown-component")
        unknown_count=decode_ampenv_loop_byte(0x20)
        self.assertIsNone(unknown_count["counter_label_if_sampled"])
        with self.assertRaises(ValueError):
            decode_ampenv_loop_byte(256)

    def test_evidence_self_consistent_without_raw_files(self):
        result=verify_reference_metadata()
        self.assertEqual(result["local_samples_reported"],13)
        self.assertEqual(result["combined_hex"],"13")
        self.assertTrue(result["metadata_self_consistent"])
        self.assertFalse(result["raw_pc2_body_hashes_verified_here"])

    def test_atlas_and_all_four_layer_offsets(self):
        self.assertFalse(self.atlas["installation_ready"])
        self.assertEqual(self.atlas["schema_version"],"0.6")
        entry=next(x for x in self.atlas["fields"]
                   if x["id"]=="ampenv_loop_selector_and_count_candidate")
        self.assertEqual(entry["relative_offset"],103)
        self.assertEqual(entry["absolute_offsets_per_layer"],
                         [[393],[625],[857],[1089]])
        self.assertEqual(len(entry["evidence_levels"]),3)
        self.assertFalse(entry["pc1x_installation_tested"])

    def test_1234_layer_read_only_inspection(self):
        data=bytearray(1218)
        samples=(0x00,0x03,0x13,0x04)
        for i,v in enumerate(samples):
            data[290+232*i+103]=v
            data[290+232*i+116]=0xAA
        layer=inspect_layer_loop(bytes(data),2)
        self.assertEqual(layer["absolute_decoded_offset"],857)
        self.assertEqual(layer["loop_label_if_sampled"],"Seg3F")
        self.assertEqual(layer["counter_label_if_sampled"],"2x")
        self.assertFalse(layer["candidate_pc1x_hardware_echo_verified"])
        wrapped=inspect_decoded_body(bytes(data))
        self.assertEqual([x["ampenv_segment_candidates_v05"]["ampenv_loop_counter_shared_byte_v06"]["raw_hex"]
                          for x in wrapped["layers"]],["00","03","13","04"])
        self.assertEqual(wrapped["layers"][0]["ampenv_segment_candidates_v05"]
                         ["unassigned_byte_after_release2_time"]["raw_hex"],"AA")
        self.assertTrue(wrapped["layers"][0]["ampenv_segment_candidates_v05"]["loop_control_offset_known"])

    def test_independent_corpus_profiler_synthetic(self):
        data=bytearray(290+2*232)
        data[290+103]=0x13
        data[290+72]=0
        data[522+103]=0x04
        data[522+72]=1
        data[522+116]=3
        rows=extract_records([{"name":"Synthetic","data":bytes(data)}])
        self.assertEqual(len(rows),2)
        summary=summarize(rows)
        self.assertEqual(summary["records"],2)
        self.assertEqual(summary["unknown_selector_04_occurrences"],1)
        self.assertEqual(summary["upper_count_code_over_3_occurrences"],0)
        self.assertEqual(summary["unassigned_116_nonzero_count"],1)
        self.assertEqual(summary["grouped_by_natural"]["0"]["layer_records"],1)
        self.assertEqual(summary["grouped_by_natural"]["1"]["layer_records"],1)

    def test_reject_wrong_sizes(self):
        self.assertEqual(extract_records([{"name":"x","data":bytes(1306)}]),[])
        with self.assertRaises(ValueError):
            summarize([])
        with self.assertRaises(ValueError):
            inspect_layer_loop(bytes(12),0)


if __name__=="__main__":
    unittest.main()
