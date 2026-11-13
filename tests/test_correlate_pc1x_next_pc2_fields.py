import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from correlate_pc1x_next_pc2_fields import profile_programs


class TestPC1XPC2CrossModelFields(unittest.TestCase):
    def test_layer_relative_offsets_163_and_184(self):
        data=bytearray(290+4*232)
        for layer in range(4):
            data[290+232*layer+163] = (174,174,177,177)[layer]
            data[290+232*layer+184] = (244,0,244,0)[layer]
        result=profile_programs([{"name":"Example","data":bytes(data)}])
        self.assertEqual(result["candidate_layer_records"],4)
        field=result["fields"]["pc1x_byte_453_candidate_keymap"]
        self.assertEqual(field["absolute_layer1_offset"],453)
        self.assertEqual(field["counts_for_pc1x_observed_values"][0]["pc2_count"],2)
        self.assertEqual(field["counts_for_pc1x_observed_values"][1]["pc2_count"],2)
        self.assertEqual(result["fields"]["pc1x_byte_474_candidate_filter"]["absolute_layer1_offset"],474)

    def test_reject_different_length_models(self):
        result=profile_programs([{"name":"Other","data":bytes(1306)}])
        self.assertEqual(result["candidate_layer_records"],0)


if __name__ == "__main__":
    unittest.main()
