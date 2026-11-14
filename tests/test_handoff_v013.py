"""Metadata and synthetic read-only DSP tests for PC1X handoff v0.13."""
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from inspect_dsp_context_v013 import inspect_dsp_context

class HandoffV013(unittest.TestCase):
    def test_existing_manifests(self):
        for i in range(1,4):
            p=ROOT/f"coordination/results/PC1X-{i:03d}/manifest.json"
            m=json.loads(p.read_text(encoding="utf-8"))
            self.assertFalse(m["hardware_tested"])
            for s in m["samples"].values():
                self.assertEqual(s["bytes"],82752)
                self.assertEqual(len(s["sha256"]),64)
                self.assertEqual(s["storage"],"local_only")
            for name,diffs in m["diffs"].items():
                source,target=name.split("->")
                self.assertIn(source,m["samples"])
                self.assertIn(target,m["samples"])
                if not diffs:
                    self.assertEqual(m["samples"][source]["sha256"],m["samples"][target]["sha256"])
                for d in diffs:
                    body=d.get("body_offset",d.get("pc2_body_offset"))
                    self.assertEqual(body,194+d["layer_relative_offset"])
                    self.assertEqual(d["file_offset"],50374+body)
                    self.assertNotEqual(d["before"],d["after"])
            for img in m.get("screenshots",[]):
                f=p.parent/img["name"]
                self.assertTrue(f.is_file())
                self.assertEqual(f.stat().st_size,img["bytes"])

    def test_atlas_55_fields_and_no_install(self):
        data=json.loads((ROOT/"schemas/pc1x-layer-field-atlas-v0.13.json").read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"],"0.13")
        self.assertEqual(len(data["fields"]),55)
        self.assertFalse(data["installation_ready"])
        dsp1=next(f for f in data["fields"] if f["id"]=="dsp1_function_selector_candidate")
        self.assertEqual([p["hex"] for p in dsp1["pc2_manager_sampled_values"]],["02","03","04","33"])
        dsp2=next(f for f in data["fields"] if f["id"]=="dsp2_function_selector_candidate")
        self.assertEqual(dsp2["absolute_offsets_per_layer"],[[489],[721],[953],[1185]])
        self.assertEqual([p["hex"] for p in dsp2["pc2_manager_sampled_values"]],["13","14"])
        self.assertFalse(dsp2["general_codec_verified"])

    def test_synthetic_gui_hints_do_not_claim_pc1x_validation(self):
        body=bytearray(290+4*232)
        for i in range(4):
            start=290+i*232
            body[start+180]=[1,2,2,1][i]
            body[start+183]=[0x33,0x0F,0x02,0xAA][i]
            body[start+199]=[0x14,0x13,0x14,0x14][i]
            body[start+227]=[1,7,5,0][i]
        l1=inspect_dsp_context(bytes(body),0)
        l2=inspect_dsp_context(bytes(body),1)
        l3=inspect_dsp_context(bytes(body),2)
        l4=inspect_dsp_context(bytes(body),3)
        self.assertEqual(l1["dsp1_candidate"]["pc2_editor_sample_label"],"PARA MID")
        self.assertIsNone(l1["dsp2_candidate"]["pc2_editor_sample_label_if_algorithm2"])
        self.assertEqual(l2["dsp2_candidate"]["pc2_editor_sample_label_if_algorithm2"],"SHAPER")
        self.assertEqual(l3["dsp2_candidate"]["pc2_editor_sample_label_if_algorithm2"],"DIST")
        self.assertIsNone(l4["dsp1_candidate"]["pc2_editor_sample_label"])
        self.assertIsNone(l1["clipping_related_candidate"]["pc2_gui_sample_if_explicit_solar_reference"])
        self.assertFalse(l3["device_pc1x_dsp_verified"])
        with self.assertRaises(ValueError):
            inspect_dsp_context(bytes(body),4)

if __name__=="__main__":
    unittest.main()
