import unittest
from tools.verify_pc1x_flash_frame_sequence import decode21, analyze_messages


def synthetic_messages():
    header=b"\xf0\x07\x00\x30\x01\x04\x01"+b"\x00"*31+b"\xf7"
    footer=b"\xf0\x07\x00\x30\x01\x04\x00"+b"\x00"*5+b"\xf7"
    blocks=[]
    for i in range(1,32):
        value=i*32
        digits=bytes([(value>>14)&127,(value>>7)&127,value&127])
        block=(b"\xf0\x07\x00\x30\x01\x04\x02"+b"\x00"*3+digits+
               b"\x00"*6+b"\x00"*74899+b"\xf7")
        blocks.append(block)
    return [header]+blocks+blocks[27:31]+[footer]


class TestPC1XFlashFrameSequence(unittest.TestCase):
    def test_expected_index_sequence(self):
        messages=synthetic_messages()
        result=analyze_messages(messages)
        self.assertTrue(result["indices_match_32x_1_to_31_plus_repeat_last_four"])
        self.assertTrue(all(delta==32 for delta in result["first31_consecutive_deltas"]))
        self.assertTrue(all(pair["same_bytes"] for pair in result["repeated_frame_pairs"]))

    def test_decode21(self):
        self.assertEqual(decode21(bytes([0,7,96])), 992)
        with self.assertRaises(ValueError):
            decode21(b"\x80\x00\x00")

    def test_wrong_count_rejected(self):
        with self.assertRaises(ValueError):
            analyze_messages(synthetic_messages()[:-1])


if __name__ == "__main__":
    unittest.main()
