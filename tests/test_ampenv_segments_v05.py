import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))

from inspect_ampenv_segments import load_reference, inspect_layer_segments
from profile_pc2_ampenv_segments import extract_records, summarize
from inspect_pc1x_program_layers import inspect_decoded_body

ATLAS = ROOT/"schemas"/"pc1x-layer-field-atlas-v0.5.json"


class TestFullAmpenvSegmentsV05(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=load_reference()
        cls.atlas=json.loads(ATLAS.read_text(encoding="utf-8"))

    def test_13_fields_39_variants_and_unique_relative_offsets(self):
        entries=self.source["field_entries"]
        self.assertEqual(len(entries),13)
        self.assertEqual(sum(len(x["isolated_variants"]) for x in entries),39)
        self.assertEqual(len({x["relative_layer_offset"] for x in entries}),13)
        self.assertEqual(sorted(x["relative_layer_offset"] for x in entries),
                         [104,105,106,107,108,109,110,111,112,113,114,115,117])
        self.assertNotIn(116,[x["relative_layer_offset"] for x in entries])
        self.assertEqual(self.source["additional_observations"]["resets_checked_count"],9)

    def test_every_sampled_level_percent_equals_byte(self):
        for entry in self.source["field_entries"]:
            if entry["kind"]!="level_pct":
                continue
            for sample in [entry["reference"],*entry["isolated_variants"]]:
                self.assertEqual(sample["byte"],sample["display"])
                self.assertEqual(int(sample["hex"],16),sample["byte"])

    def test_positive_time_formula_and_special_zero(self):
        for entry in self.source["field_entries"]:
            if entry["kind"]!="time_s":
                continue
            for sample in [entry["reference"],*entry["isolated_variants"]]:
                byte,seconds=sample["byte"],sample["display"]
                if byte==0:
                    self.assertEqual(seconds,0)
                else:
                    self.assertAlmostEqual(seconds,0.02*(byte-3),places=8)

    def test_full_field_atlas_4_layer_offsets_and_no_device_validation(self):
        fields={f["id"]:f for f in self.atlas["fields"]}
        self.assertFalse(self.atlas["installation_ready"])
        self.assertEqual(self.atlas["schema_version"],"0.5")
        self.assertEqual(len(self.atlas["envelope_interpretation"]["fields_from_full_ampenv_test"]),13)
        for entry in self.source["field_entries"]:
            matching=[f for f in fields.values()
                      if f["relative_offset"]==entry["relative_layer_offset"] and
                      f["field_role"].startswith("Ampenv / ")]
            self.assertEqual(len(matching),1)
            f=matching[0]
            self.assertEqual(f["absolute_offsets_per_layer"],
                             [[290+232*i+entry["relative_layer_offset"]] for i in range(4)])
            self.assertFalse(f["pc1x_writable_parameter_confirmed"])
            self.assertEqual(len(f["pc2_editor_sampled_values"]),4)
            self.assertEqual({x["tier"] for x in f["evidence_levels"]},
                             {"STAT_PC2","EDITOR_PC2","DEVICE_PC1X"})

    def test_local_inspector_samples_and_unassigned_116(self):
        b=bytearray(1218)
        for layer in range(4):
            start=290+232*layer
            for entry in self.source["field_entries"]:
                b[start+entry["relative_layer_offset"]]=entry["reference"]["byte"]
            b[start+116]=0xB3
        r=inspect_layer_segments(bytes(b),0,reference=self.source)
        self.assertEqual(len(r["amplitude_envelope_13_field_candidates"]),13)
        self.assertTrue(all(x["sample_matched"] for x in r["amplitude_envelope_13_field_candidates"]))
        self.assertEqual(r["unassigned_byte_after_release2_time"]["absolute_offset"],406)
        self.assertEqual(r["unassigned_byte_after_release2_time"]["raw_hex"],"B3")
        self.assertTrue(r["unassigned_byte_after_release2_time"]["not_labeled_as_release3_level"])
        wrapped=inspect_decoded_body(bytes(b))
        self.assertEqual(wrapped["layers"][0]["ampenv_segment_candidates_v05"]["layer_number"],1)
        self.assertEqual(wrapped["layers"][3]["ampenv_segment_candidates_v05"]["layer_number"],4)

    def test_unknown_code_does_not_guess_segment_duration(self):
        b=bytearray(1218)
        b[290+107]=3  # unsampled duration code 03
        result=inspect_layer_segments(bytes(b),0,reference=self.source)
        attack2=next(x for x in result["amplitude_envelope_13_field_candidates"]
                     if x["id"]=="attack2_time")
        self.assertFalse(attack2["sample_matched"])
        self.assertIsNone(attack2["pc2_editor_display_if_exact_sample"])
        b[290+107]=0
        r=inspect_layer_segments(bytes(b),0,reference=self.source)
        attack2=next(x for x in r["amplitude_envelope_13_field_candidates"]
                     if x["id"]=="attack2_time")
        self.assertEqual(attack2["pc2_editor_display_if_exact_sample"],"0.000 s")

    def test_official_profile_synthetic_input(self):
        b=bytearray(290+2*232)
        for layer in range(2):
            offset=290+layer*232
            for entry in self.source["field_entries"]:
                b[offset+entry["relative_layer_offset"]]=entry["reference"]["byte"]
            b[offset+72]=layer
            b[offset+116]=12+layer
        rows=extract_records([{"name":"Synthetic","data":bytes(b)}],self.source)
        r=summarize(rows,self.source)
        self.assertEqual(r["layers_profiled"],2)
        self.assertEqual(len(r["fields"]),13)
        self.assertEqual(r["unassigned_relative_116"]["distinct_raw_values"],2)
        self.assertEqual(r["natural_value_distribution"],
                         [{"value":0,"count":1},{"value":1,"count":1}])
        self.assertEqual(r["fields"]["attack1_level"]["distinct_raw_values"],1)

    def test_reject_short_or_non_program_data(self):
        self.assertEqual(extract_records([{"name":"Other","data":bytes(1306)}],self.source),[])
        with self.assertRaises(ValueError):
            inspect_layer_segments(bytes(300),0,reference=self.source)
        with self.assertRaises(ValueError):
            summarize([],self.source)


if __name__ == "__main__":
    unittest.main()
