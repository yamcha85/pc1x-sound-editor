import unittest
from tools.profile_pc2_stereo_keymap_pairs import records_from_programs, analyze_records

class TestStereoKeymapCandidateProfiler(unittest.TestCase):
    def test_two_distinct_16bit_fields_with_four_layers(self):
        body=bytearray(290+4*232)
        for layer in range(4):
            start=290+layer*232
            a=(174,177,274,999)[layer]
            b=(177,177,280,999)[layer]
            body[start+162:start+164]=a.to_bytes(2,"big")
            body[start+158:start+160]=b.to_bytes(2,"big")
        records=records_from_programs([{"name":"synthetic","data":bytes(body)}])
        report=analyze_records(records)
        self.assertEqual(report["layer_records"],4)
        self.assertEqual(report["same_16bit_value_in_both_fields"],2)
        self.assertEqual(report["different_16bit_value_in_fields"],2)
        self.assertEqual(report["candidate_fields"]["B"]["first_layer_absolute"],[448,449])
        self.assertEqual(report["observations"]["b"]["max"],999)

    def test_does_not_force_an_incompatible_object_size(self):
        self.assertEqual(records_from_programs([{"name":"synthetic","data":bytes(1306)}]),[])
        with self.assertRaises(ValueError):
            analyze_records([])
