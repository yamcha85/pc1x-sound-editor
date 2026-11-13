import unittest
from tools.diff_program_sysex import parse_raw_syx, compare, contiguous_ranges


class TestProgramDumpDiff(unittest.TestCase):
    def test_changes_and_checksum_positions(self):
        a=bytes.fromhex("f0 07 00 30 01 04 01 22 f7")
        b=bytes.fromhex("f0 07 00 30 01 08 01 26 f7")
        d=compare(a,b)
        self.assertEqual(d["different_byte_count_in_common_span"],2)
        self.assertEqual(d["changed_ranges_in_common_span"],[[5,5],[7,7]])
        self.assertEqual([x["xor_mask"] for x in d["first_changed_bytes"]],["0c","04"])

    def test_parser_rejects_incomplete_syx(self):
        with self.assertRaises(ValueError):
            parse_raw_syx(bytes.fromhex("f0 07 00 30"))

    def test_multi_message(self):
        self.assertEqual(len(parse_raw_syx(bytes.fromhex("f0 07 f7 f0 07 01 f7"))),2)

    def test_empty_ranges(self):
        self.assertEqual(contiguous_ranges([]),[])


if __name__=="__main__":
    unittest.main()
