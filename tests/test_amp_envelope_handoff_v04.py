import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "tools"))

from tools.inspect_pc1x_program_layers import inspect_decoded_body
from tools.profile_pc2_amp_envelope_fields import extract_layers, summarize

EVIDENCE=json.loads((ROOT/"evidence"/"pc1x-next-amp-envelope-2026-11-13.json").read_text(encoding="utf-8"))
ATLAS=json.loads((ROOT/"schemas"/"pc1x-layer-field-atlas-v0.4.json").read_text(encoding="utf-8"))


class TestEnvelopeHandoff(unittest.TestCase):
    def test_sampled_editor_times_only(self):
        params={p["id"]:p for p in EVIDENCE["controlled_editor_params"]}
        self.assertEqual(EVIDENCE["corpora"]["natural_toggle_pc2_extracted_offset"],266)
        self.assertEqual(sum(len(p["variants"]) for p in params.values() if p["id"]!="ampenv_natural"),12)
        for name in ("ampenv_attack1_time","ampenv_release1_time"):
            p=params[name]
            for point in [p["baseline"],*p["variants"]]:
                self.assertAlmostEqual(point["display_seconds"], 0.02*(point["byte_decimal"]-3),places=7)
        self.assertEqual(EVIDENCE["offset_alignment"]["compared_bytes_per_layer"],[232,232,232,206])
        self.assertEqual(EVIDENCE["offset_alignment"]["layer1_differing_relative_offsets"],[158,159])

    def test_atlas_v04_offsets_and_tiers(self):
        self.assertEqual(ATLAS["schema_version"],"0.4")
        self.assertFalse(ATLAS["installation_ready"])
        fields={f["id"]:f for f in ATLAS["fields"]}
        for id,rel in [
            ("ampenv_natural_flag_candidate",72),
            ("env_control_attack_adjust_candidate",73),
            ("env_control_release_adjust_candidate",82),
            ("ampenv_attack1_segment_time_candidate",105),
            ("ampenv_release1_segment_time_candidate",113),
        ]:
            f=fields[id]
            self.assertEqual(f["relative_offset"],rel)
            self.assertEqual(f["pc2_manager_extracted_layer1_offset"],194+rel)
            self.assertEqual(f["absolute_offsets_per_layer"],
                             [[290+i*232+rel] for i in range(4)])
            self.assertEqual({e["tier"] for e in f["evidence_levels"]},
                             {"STAT_PC2","EDITOR_PC2","DEVICE_PC1X"})
            self.assertFalse(f["pc1x_installation_tested"])
        self.assertFalse(ATLAS["envelope_interpretation"]["full_ADSR_layout_known"])

    def test_reader_does_not_extrapolate_unknown_values(self):
        body=bytearray(290+4*232)
        for i in range(4):
            start=290+i*232
            for rel,val in ((72,1),(73,230),(82,14),(105,25),(113,32)):
                body[start+rel]=val
        result=inspect_decoded_body(bytes(body))
        fields=result["layers"][0]["amplitude_envelope_candidates"]["fields"]
        self.assertEqual(fields["natural"]["absolute_decoded_offset"],362)
        self.assertEqual(fields["attack_adjust"]["pc2_editor_display_if_sampled"],"0.090x")
        self.assertEqual(fields["release_adjust"]["pc2_editor_display_if_sampled"],"3.600x")
        self.assertEqual(fields["attack1_time"]["pc2_editor_display_if_sampled"],0.44)
        self.assertEqual(fields["release1_time"]["pc2_editor_display_if_sampled"],0.58)
        self.assertFalse(result["layers"][0]["amplitude_envelope_candidates"]["pc1x_hardware_write_echo_verified"])
        body[395]=200
        unknown=inspect_decoded_body(bytes(body))["layers"][0]["amplitude_envelope_candidates"]["fields"]
        self.assertIsNone(unknown["attack1_time"]["pc2_editor_display_if_sampled"])

    def test_official_corpus_profiler_synthetic_input(self):
        body=bytearray(290+2*232)
        for i in range(2):
            start=290+i*232
            body[start+72]=i
            body[start+73]=230+i
            body[start+82]=14-i
            body[start+105]=25+i
            body[start+113]=32+i
        rows=extract_layers([{"name":"Synthetic","data":bytes(body)}])
        summary=summarize(rows)
        self.assertEqual(summary["layer_records"],2)
        self.assertEqual(summary["natural_raw_value_distribution"],
                         [{"raw_value":0,"count":1},{"raw_value":1,"count":1}])
        self.assertEqual(summary["fields"]["attack1_time"]["distinct_raw_values"],2)
        self.assertEqual(summary["by_natural_raw_value"]["0"]["layers"],1)
        self.assertEqual(summary["by_natural_raw_value"]["1"]["layers"],1)
        self.assertEqual(summary["by_natural_raw_value"]["0"]["fields"]["attack1_time"]["nonzero_count"],1)

    def test_wrong_size_rejected(self):
        self.assertEqual(extract_layers([{"name":"X","data":bytes(800)}]),[])
        with self.assertRaises(ValueError):
            summarize([])


if __name__=="__main__":
    unittest.main()
