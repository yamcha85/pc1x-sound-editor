import unittest
from tools.verify_pc2_16bit_keymaps import analyze_records

class TestSixteenBitKeymapIds(unittest.TestCase):
    def test_high_and_low_bytes_combine_in_big_endian_order(self):
        records = [
            {"name":"Sawtooth", "layer":1, "byte_162":0,"byte_163":174,"byte_164":0},
            {"name":"Dullest", "layer":2,"byte_162":0,"byte_163":177,"byte_164":0},
            {"name":"Silence", "layer":1,"byte_162":3,"byte_163":231,"byte_164":0},
            {"name":"Extended", "layer":1,"byte_162":1,"byte_163":173,"byte_164":0},
        ]
        report=analyze_records(records)
        self.assertEqual(report["combined_id_range"],[174,999])
        self.assertEqual(report["number_of_reference_id_matches"],3)
        self.assertEqual(len(report["presence_of_documented_keymap_999"]),1)
        self.assertEqual(report["presence_of_documented_keymap_999"][0]["id_be16"],999)
        self.assertTrue(report["next_byte_164_always_zero"])

    def test_empty_records_rejected(self):
        with self.assertRaises(ValueError):
            analyze_records([])
