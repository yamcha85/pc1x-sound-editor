import unittest
from tools.inspect_pc2_program_wire import (
    candidate_name_spans, checksum_descriptors, examine_messages, read_length_field
)


class TestWireStructure(unittest.TestCase):
    def test_size_base128_and_header_analysis(self):
        # Synthetic messages deliberately do not model the complete real PC2 protocol.
        def message(size, name):
            return (bytes([0xf0, 0x07, 0, 0x78, 0x09, 1, 0x0a, 1, 1, 0,
                           size >> 7, size & 127, 0]) + name.encode("ascii") +
                    b"\x00" + bytes([1] * 8) + b"\x01\xf7")
        a = message(522, "Grand Piano")
        b = message(754, "Piano Pad")
        self.assertEqual(read_length_field(a), 522)
        spans = candidate_name_spans(a)
        self.assertTrue(any("Grand Piano" in x["text"] for x in spans))
        report = examine_messages([a, b], "test")
        self.assertEqual(report["messages"], 2)
        self.assertEqual(len(report["header_examples"]), 2)

    def test_bad_frames_rejected(self):
        with self.assertRaises(ValueError):
            read_length_field(b"\xf0\x07\xf7")

    def test_checksums_are_descriptive(self):
        msgs = [b"\xf0\x07\x01\xf7", b"\xf0\x07\x02\xf7"]
        d = checksum_descriptors(msgs)
        self.assertEqual(sum(n for _, n in d["wire_sum_mod128_histogram"]), 2)


if __name__ == "__main__":
    unittest.main()
