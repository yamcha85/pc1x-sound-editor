import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from inspect_pad_dsp2_v014 import inspect_pad_dsp2

class TestHandoffV014(unittest.TestCase):
    def test_atlas_sample_and_scope(self):
        atlas=json.loads((ROOT/"schemas"/"pc1x-layer-field-atlas-v0.14.json").read_text(encoding="utf-8"))
        self.assertEqual(atlas["schema_version"],"0.14")
        self.assertFalse(atlas["installation_ready"])
        self.assertEqual(len(atlas["fields"]),56)
        pad=next(f for f in atlas["fields"] if f["id"]=="amplification_pad_candidate")
        self.assertEqual(pad["absolute_offsets_per_layer"],[[516],[748],[980],[1212]])
        self.assertFalse(pad["installation_tested"])
        dsp2=next(f for f in atlas["fields"] if f["id"]=="dsp2_function_selector_candidate")
        self.assertEqual([x["hex"] for x in dsp2["pc2_manager_sampled_values"]],["13","14","1B"])
        self.assertFalse(dsp2["general_codec_verified"])

    def test_conditional_reader_and_unknown(self):
        b=bytearray(290+4*232)
        for i in range(4):
            start=290+i*232
            b[start+180]=[1,2,2,2][i]
            b[start+226]=[1,2,255,0][i]
            b[start+199]=[0x13,0x1B,0x14,0x99][i]
        self.assertIsNone(inspect_pad_dsp2(b,0)["amplification_pad_candidate"]["pc2_sample_label"])
        self.assertEqual(inspect_pad_dsp2(b,0,pc2_solar_algorithm1_confirmed=True)["amplification_pad_candidate"]["pc2_sample_label"],"6 dB")
        self.assertEqual(inspect_pad_dsp2(b,1,pc2_algorithm2_confirmed=True)["dsp2_candidate"]["pc2_sample_label"],"SW+SHP")
        self.assertIsNone(inspect_pad_dsp2(b,2,pc2_solar_algorithm1_confirmed=True)["amplification_pad_candidate"]["pc2_sample_label"])
        self.assertIsNone(inspect_pad_dsp2(b,3,pc2_algorithm2_confirmed=True)["dsp2_candidate"]["pc2_sample_label"])
        self.assertFalse(inspect_pad_dsp2(b,1)["device_pc1x_dsp_verified"])
        with self.assertRaises(ValueError):
            inspect_pad_dsp2(b,4)

    def test_handoff_manifests(self):
        for i in (5,6):
            root=ROOT/f"coordination/results/PC1X-{i:03d}"
            m=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
            self.assertFalse(m["hardware_tested"])
            for s in m["samples"].values():
                self.assertEqual(s["bytes"],82752)
                self.assertEqual(s["storage"],"local_only")
                self.assertEqual(len(s["sha256"]),64)
            for pair,changes in m["diffs"].items():
                left,right=pair.split("->")
                if not changes:
                    self.assertEqual(m["samples"][left]["sha256"],m["samples"][right]["sha256"])
                for ch in changes:
                    self.assertEqual(ch["file_offset"],50374+ch["body_offset"])
                    self.assertEqual(ch["body_offset"],194+ch["layer_relative_offset"])
