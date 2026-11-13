import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))

from profile_pc2_dsp_structural_windows import (
    WINDOWS,SOURCE1_REL,collect_layers,summarize,shannon
)


class TestDSPStructuralWindows(unittest.TestCase):
    def test_windows_are_sixteen_bytes_and_source_anchor_plus_six(self):
        self.assertEqual(WINDOWS,{
            "pitch":(166,181),
            "dsp1_frequency_observed":(182,197),
            "dsp2_hypothetical":(198,213),
            "final_amp":(214,229)
        })
        for name,(lo,hi) in WINDOWS.items():
            self.assertEqual(hi-lo+1,16)
            self.assertEqual(SOURCE1_REL[name],lo+6)

    def test_synthetic_programs_and_unlabeled_candidates(self):
        data=bytearray(290+4*232)
        for i in range(4):
            base=290+i*232
            # Stable ASCII-like record markers visible in the actual PC2 GM corpus.
            data[base+182]=0x50
            data[base+198]=0x51
            data[base+214]=0x52
            data[base+215]=0x01
            data[base+183]=2+i
            data[base+199]=15+i
            # Distinct known and hypothetical Source1-like positions.
            for rel in (172,188,204,220):
                data[base+rel]=112+i
            # Variable *pre-source* bytes but no asserted semantics.
            for rel in (167,185,200,217):
                data[base+rel]=i+1
            data[base+184]=i*4
        rows=collect_layers([{"name":"Synthetic","data":bytes(data)}])
        self.assertEqual(len(rows),4)
        report=summarize(rows)
        self.assertEqual(report["candidate_layer_records"],4)
        self.assertTrue(report["repeated_record_markers"]["all_layers_match"])
        self.assertEqual(report["repeated_record_markers"]["raw_hex"],["50","51","52"])
        self.assertEqual(report["repeated_record_markers"]["distinct_codes_183"],4)
        self.assertEqual(report["repeated_record_markers"]["distinct_codes_199"],4)
        reps=report["candidate_program_layer_examples_for_supervised_dsp_name_match"]
        self.assertEqual(len(reps),4)
        self.assertEqual({x["program"] for x in reps},{"Synthetic"})
        self.assertEqual({x["layer_number"] for x in reps},{1,2,3,4})
        self.assertEqual(set(report["windows"]),set(WINDOWS))
        self.assertEqual(report["windows"]["dsp2_hypothetical"]["anchor_source1_relative_candidate"],204)
        self.assertFalse(report["windows"]["dsp2_hypothetical"]["source1_known_from_editor"])
        self.assertTrue(report["windows"]["dsp2_hypothetical"]["source1_like_position_untested"])
        for name in WINDOWS:
            self.assertEqual(len(report["windows"][name]["descriptors"]),16)
            self.assertEqual(report["windows"][name]["pre_source_six_byte_unique_signatures"],4)
        candidates=report["unlabeled_pre_source_offsets_to_ask_editor_agent_about"]
        offsets={x["relative_offset"] for x in candidates}
        self.assertTrue({167,184,185,200,217}.issubset(offsets))
        self.assertFalse(any(x in offsets for x in (172,188,204,220)))
        self.assertTrue(all("NOT identified" in x["interpretation"] for x in candidates))

    def test_no_semantics_or_device_authorization_in_summary(self):
        rows=collect_layers([{"name":"Silent","data":bytes(290+232)}])
        r=summarize(rows)
        self.assertEqual(r["evidence_tier"],"STAT_PC2 only, no algorithm byte identities verified")
        self.assertEqual(r["unlabeled_pre_source_offsets_to_ask_editor_agent_about"],[])
        self.assertFalse(r["windows"]["dsp1_frequency_observed"]["source1_like_position_untested"])
        self.assertTrue(any("OS 2.02" in s for s in r["important_limits"]))
        self.assertEqual(r["windows"]["final_amp"]["source2_quartet_relative_if_same_layout"],[222,223,224,225])

    def test_reject_wrong_length_and_empty_summary(self):
        self.assertEqual(collect_layers([{"name":"Wrong","data":bytes(1306)}]),[])
        with self.assertRaises(ValueError):
            summarize([])

    def test_entropy_formula(self):
        from collections import Counter
        self.assertEqual(shannon(Counter({0:4})),0.)
        self.assertEqual(shannon(Counter({0:2,1:2})),1.)
        self.assertEqual(shannon(Counter({0:1,1:1,2:1,3:1})),2.)


if __name__=="__main__":
    unittest.main()
