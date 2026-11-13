import unittest

from tools.profile_pc2_stereo_bit_0x20 import extract_records, summarize

class TestPC2StereoBit20(unittest.TestCase):
    def test_stereo_bit_and_b_keymap_are_distinct_fields(self):
        def prog(name, flag, b):
            payload=bytearray(522)
            payload[290+7]=flag
            payload[290+158:290+160]=b.to_bytes(2,"big")
            payload[290+162:290+164]=(174).to_bytes(2,"big")
            return {"name":name,"data":bytes(payload)}
        rows=extract_records([
            prog("OFF",0x02,0),
            prog("ON",0x22,999),
            prog("ON2",0x26,124)
        ])
        self.assertEqual([r["candidate_stereo_bit_0x20"] for r in rows],
                         [False,True,True])
        report=summarize(rows)
        self.assertEqual(report["layers_examined"],3)
        self.assertEqual(report["bit_set_group"]["layers"],2)
        self.assertEqual(report["bit_set_group"]["keymap_b_999_silence"],1)
        self.assertEqual(report["bit_clear_group"]["keymap_b_zero"],1)
        self.assertEqual(report["pc1x_four_layer_candidate_offsets"],
                         [297,529,761,993])

    def test_model_rejects_other_lengths(self):
        self.assertEqual(extract_records([{"name":"other","data":bytes(864)}]),[])
        with self.assertRaises(ValueError):
            summarize([])
