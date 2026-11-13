import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "tools"))
from inspect_pc1x_program_layers import inspect_decoded_body, inspect_frame
from probe_sound_engine import encode_stream

class TestPC1XNextLayerInspection(unittest.TestCase):
    def test_four_layer_reference_ids(self):
        body=bytearray(290+4*232)
        for layer,id_value in enumerate((174,174,177,177)):
            start=290+232*layer
            body[start+162]=(id_value>>8)&255
            body[start+163]=id_value&255
            b_id=(999 if layer==0 else 177)
            body[start+158]=(b_id>>8)&255
            body[start+159]=b_id&255
            body[start+184]=(244 if layer==0 else 0)
            body[start+7]=(0x02 if layer<2 else 0x26)
        record=inspect_decoded_body(bytes(body))
        self.assertEqual(record["candidate_layer_count"],4)
        self.assertEqual([layer["stereo_bit_0x20_candidate"]["offset"] for layer in record["layers"]],[297,529,761,993])
        self.assertEqual([layer["stereo_bit_0x20_candidate"]["bit_0x20_set"] for layer in record["layers"]],[False,False,True,True])
        self.assertEqual(record["layers"][0]["filter_coarse_candidate"]["pc2_controlled_editor_note_code_if_same_codec"],-12)
        self.assertEqual([x["stereo_keymap_selector_b_candidate"]["value_unsigned16_be_candidate"]
                          for x in record["layers"]],[999,177,177,177])
        self.assertEqual(record["layers"][0]["stereo_keymap_selector_b_candidate"]["high_offset"],448)
        self.assertEqual(record["layers"][0]["stereo_keymap_selector_b_candidate"]["low_offset"],449)
        self.assertEqual(record["layers"][3]["stereo_keymap_selector_b_candidate"]["high_offset"],1144)
        self.assertEqual(record["layers"][3]["stereo_keymap_selector_b_candidate"]["low_offset"],1145)
        self.assertEqual([row["keymap_id_candidate"]["value_unsigned16_be"]
                          for row in record["layers"]],[174,174,177,177])
        self.assertEqual(record["layers"][0]["keymap_id_candidate"]
                         ["name_in_official_pc2_manual_subset"],"Sawtooth Wave")
        self.assertEqual(record["layers"][2]["keymap_id_candidate"]
                         ["name_in_official_pc2_manual_subset"],"Saw Wave Dullest")
        self.assertEqual(record["layers"][0]["filter_coarse_candidate"]
                         ["if_signed_twos_complement"],-12)

    def test_extended_keymap_999(self):
        body=bytearray(522)
        body[452]=3
        body[453]=231
        row=inspect_decoded_body(bytes(body))["layers"][0]
        self.assertEqual(row["keymap_id_candidate"]["value_unsigned16_be"],999)

    def test_synthetic_wire_frame(self):
        body=bytearray(1218)
        body[453]=174
        msg_header=b"\xf0\x07"+b"\x00"*23
        encoded=encode_stream(bytes(body),"msb")
        msg=msg_header+encoded+bytes([sum(encoded)&127,0xf7])
        report=inspect_frame(msg)
        self.assertEqual(report["sysex_bytes"],1419)
        self.assertEqual(report["sysex_prefix_bytes"],25)
        self.assertTrue(report["checksum_ok"])

    def test_unknown_size_rejected(self):
        with self.assertRaises(ValueError):
            inspect_decoded_body(bytes(600))
