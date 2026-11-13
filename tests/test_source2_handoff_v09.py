import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))

from inspect_source2_fields import load_reference,inspect_layer_source2,verify_reference_metadata
from inspect_pc1x_program_layers import inspect_decoded_body
from profile_pc2_source2_fields import extract_records,summarize

ATLAS=ROOT/"schemas"/"pc1x-layer-field-atlas-v0.9.json"


class TestSource2HandoffV09(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference=load_reference()
        cls.atlas=json.loads(ATLAS.read_text(encoding="utf-8"))

    def test_twelve_fields_36_variants_12_resets(self):
        r=self.reference
        self.assertEqual(len(r["controls"]),12)
        self.assertEqual(sum(len(x["variants"]) for x in r["controls"]),36)
        self.assertEqual(r["provenance"]["locally_validated_reference_resets"],12)
        self.assertEqual(r["provenance"]["locally_validated_screenshots"],48)
        summary=verify_reference_metadata()
        self.assertTrue(summary["metadata_consistent"])
        self.assertTrue(summary["pitch_max_global_five_cents_per_code_rejected"])
        self.assertFalse(summary["raw_pc2_files_and_manifest_independently_hash_verified"])

    def test_relative_offsets_and_source2_byte_order(self):
        self.assertEqual(self.atlas["schema_version"],"0.9")
        self.assertFalse(self.atlas["installation_ready"])
        expected={
            "Pitch":[174,175,176,177],
            "Filter":[190,191,192,193],
            "Amp":[222,223,224,225],
        }
        self.assertEqual(self.atlas["source2_interpretation"]["relative_groups"],expected)
        fields={x["id"]:x for x in self.atlas["fields"]}
        self.assertEqual(len(fields),52)
        for c in self.reference["controls"]:
            f=fields[c["id"]+"_candidate"]
            rel=c["relative_layer_offset"]
            self.assertEqual(f["pc2_manager_extracted_layer1_offset"],194+rel)
            self.assertEqual(f["absolute_offsets_per_layer"],[[290+i*232+rel] for i in range(4)])
            self.assertEqual({x["tier"] for x in f["evidence_levels"]},
                             {"STAT_PC2","EDITOR_PC2","DEVICE_PC1X"})
            self.assertFalse(f["pc1x_installation_tested"])
            self.assertFalse(f["general_codec_verified"])

    def test_shared_code_context_and_different_numeric_units(self):
        records={x["id"]:x for x in self.reference["controls"]}
        for key in ("pitch_min_depth","filter_min_depth","amp_min_depth"):
            pts=[records[key]["baseline"],*records[key]["variants"]]
            self.assertEqual([p["raw"] for p in pts],[0,1,4,11])
        self.assertEqual([p["display"] for p in [records["pitch_min_depth"]["baseline"],*records["pitch_min_depth"]["variants"]]],[0,1,4,11])
        self.assertEqual([p["display"] for p in [records["filter_min_depth"]["baseline"],*records["filter_min_depth"]["variants"]]],[0,2,8,22])
        self.assertEqual([p["display"] for p in [records["amp_min_depth"]["baseline"],*records["amp_min_depth"]["variants"]]],[0,1,4,11])
        for key in ("pitch_source2","filter_source2","amp_source2","pitch_depth_source_selector","filter_depth_source_selector","amp_depth_source_selector"):
            ctrl=records[key]
            points=[ctrl["baseline"],*ctrl["variants"]]
            self.assertIn(112,[p["raw"] for p in points])
            self.assertIn(114,[p["raw"] for p in points])
            self.assertIn(1,[p["raw"] for p in points])

    def test_pitch_max_nonlinearity_preserved(self):
        entry=next(x for x in self.reference["controls"] if x["id"]=="pitch_max_depth")
        points=[entry["baseline"],*entry["variants"]]
        self.assertEqual([(x["raw"],x["display"]) for x in points],
                         [(35,50),(36,55),(39,70),(46,110)])
        self.assertEqual(50+5*(46-35),105)
        self.assertNotEqual(50+5*(46-35),points[-1]["display"])

    def test_read_only_all_four_layers_and_unknown_code(self):
        data=bytearray(1218)
        for i in range(4):
            start=290+232*i
            for ctrl in self.reference["controls"]:
                data[start+ctrl["relative_layer_offset"]]=ctrl["baseline"]["raw"]
        record=inspect_layer_source2(bytes(data),0)
        self.assertEqual([x["absolute_decoded_offset"] for x in record["source2_quartet_candidates"]["Pitch"]],
                         [464,465,466,467])
        self.assertEqual([x["absolute_decoded_offset"] for x in record["source2_quartet_candidates"]["Filter DSP1"]],
                         [480,481,482,483])
        self.assertEqual([x["absolute_decoded_offset"] for x in record["source2_quartet_candidates"]["Final Amp"]],
                         [512,513,514,515])
        self.assertTrue(all(x["sample_matched"] for g in record["source2_quartet_candidates"].values() for x in g))
        self.assertFalse(record["pc1x_hardware_write_echo_audio_verified"])
        wrapped=inspect_decoded_body(bytes(data))
        self.assertEqual(wrapped["layers"][3]["source2_quartet_candidates_v09"]["layer_number"],4)
        self.assertEqual(wrapped["layers"][3]["source2_quartet_candidates_v09"]
                         ["source2_quartet_candidates"]["Final Amp"][-1]["absolute_decoded_offset"],1211)
        data[466]=0xCC
        unknown=inspect_layer_source2(bytes(data),0)
        self.assertIsNone(unknown["source2_quartet_candidates"]["Pitch"][2]["editor_display_if_exact_sample"])

    def test_official_corpus_profiler_synthetic(self):
        body=bytearray(290+2*232)
        for i in range(2):
            start=290+232*i
            for c in self.reference["controls"]:
                body[start+c["relative_layer_offset"]]=c["baseline"]["raw"]
            body[start+72]=i
        body[290+222]=114 # Amp depth source LFO1, while Amp Source2 OFF
        body[522+225]=114 # Amp Source2 ON LFO1
        rows=extract_records([{"name":"synthetic","data":bytes(body)}],self.reference)
        report=summarize(rows,self.reference)
        self.assertEqual(report["layers"],2)
        self.assertEqual(len(report["field_statistics"]),12)
        self.assertEqual(report["group_cooccurrence"]["amp"]["source2_raw_zero_records"],1)
        self.assertEqual(report["group_cooccurrence"]["amp"]["source2_off_but_any_other_quartet_field_nonzero"],1)
        self.assertEqual(report["group_cooccurrence"]["amp"]["source2_code_72_LFO1_count"],1)

    def test_reject_short_or_invalid_program(self):
        self.assertEqual(extract_records([{"name":"x","data":bytes(1306)}],self.reference),[])
        with self.assertRaises(ValueError):
            summarize([],self.reference)
        with self.assertRaises(ValueError):
            inspect_layer_source2(bytes(5),0)
        with self.assertRaises(ValueError):
            inspect_layer_source2(bytes(1218),4)


if __name__=="__main__":
    unittest.main()
