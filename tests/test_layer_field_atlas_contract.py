import json
from pathlib import Path
import unittest

ATLAS=Path(__file__).resolve().parents[1]/"schemas"/"pc1x-layer-field-atlas-v0.1.json"

class TestLayerFieldAtlasContract(unittest.TestCase):
    def test_offset_arithmetic_and_read_only_policy(self):
        x=json.loads(ATLAS.read_text(encoding="utf-8"))
        self.assertFalse(x["installation_ready"])
        layout=x["candidate_body_layout"]
        self.assertEqual(layout["decoded_body_sizes"],[290+i*232 for i in range(1,5)])
        for field in x["fields"]:
            for i,offsets in enumerate(field["absolute_offsets_per_layer"]):
                first=layout["common_prefix_bytes"]+i*layout["layer_stride_bytes"]+field["relative_offset"]
                self.assertEqual(offsets,list(range(first,first+field["width_bytes"])))

    def test_reference_keymap_999_requires_more_than_8bits(self):
        x=json.loads(ATLAS.read_text(encoding="utf-8"))
        km=x["fields"][0]
        self.assertEqual(km["width_bytes"],2)
        self.assertEqual(km["endian"],"big")
        self.assertTrue(any(k["id"]==999 for k in km["examples_pc2"]))
