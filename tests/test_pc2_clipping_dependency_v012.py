import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from verify_pc2_clipping_dependency_v012 import check_manifest

class TestClippingDependencyV012(unittest.TestCase):
    def test_manifest_consistency_no_raw_claims(self):
        result=check_manifest()
        self.assertEqual(result["reported_samples"],10)
        self.assertEqual(result["reported_comparisons"],8)
        self.assertEqual(result["candidate_shared_bit"],"0x04")
        self.assertEqual(result["reversible_lowpass_pairs"],[("01","02"),("05","06")])
        self.assertFalse(result["candidate_shared_bit_semantics_known"])
        self.assertFalse(result["hashes_independently_recomputed"])
        self.assertFalse(result["pc1x_hardware_verified"])

    def test_atlas_stays_candidate_only(self):
        a=json.loads((ROOT/"schemas"/"pc1x-layer-field-atlas-v0.12.json").read_text(encoding="utf-8"))
        self.assertEqual(a["schema_version"],"0.12")
        self.assertEqual(len(a["fields"]),54)
        self.assertFalse(a["installation_ready"])
        f=next(x for x in a["fields"] if x["id"]=="dsp1_clipping_related_byte_candidate")
        self.assertEqual([x["hex"] for x in f["pc2_editor_sampled_values"]],["01","02","05","06"])
        self.assertEqual({x["conditional_on"]["dsp1_hex"] for x in f["pc2_editor_sampled_values"]},{"02"})
        self.assertFalse(f["pc2_manager_bit_04_hypothesis"]["separate_parameter_proven"])
        self.assertFalse(f["general_codec_verified"])
        self.assertFalse(a["dsp1_clipping_related_relative227"]["raw_01_meaning_verified"])

    def test_manifest_tamper_detected(self):
        raw=json.loads((ROOT/"evidence"/"pc2-manager-dsp1-clipping-dependency-2026-11-14.json").read_text(encoding="utf-8"))
        raw["diffs"]["C0->C1"][0]["file_offset"]=999
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as d:
            p=Path(d)/"bad.json"
            p.write_text(json.dumps(raw),encoding="utf-8")
            with self.assertRaises(ValueError):
                check_manifest(p)

if __name__=="__main__":
    unittest.main()
