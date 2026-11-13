import unittest
from tools.verify_pc2_program_checksum import checksum_candidates

class TestXsum(unittest.TestCase):
    def test_transmitted_data_sum_rule(self):
        enc=b"\x01\x02\x7f\x35"
        raw=b"\xff\x00"
        msg=b"\xf0\x07\x00"+enc+bytes([sum(enc)&127,0xf7])
        example={"encoded":enc, "data":raw, "original":msg,
                 "checksum_byte":sum(enc)&127}
        self.assertEqual(checksum_candidates(example)["encoded_sum_mod128"],
                         example["checksum_byte"])
        self.assertNotEqual(checksum_candidates(example)["decoded_sum_mod128"],
                            example["checksum_byte"])
