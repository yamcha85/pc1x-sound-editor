import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from scan_68k_candidates import scan_68k_pairs


class TestOpcodeScan(unittest.TestCase):
    def test_even_opcode_offsets_and_jsr_target(self):
        data = b"\x00\x00\x4e\xb9\x00\x00\x12\x34\x4e\x75\x00\x00"
        result = scan_68k_pairs(data)
        self.assertEqual(result["JSR_ABS_LONG"]["count"], 1)
        self.assertEqual(result["JSR_ABS_LONG"]["first_matches"][0]["byte_offset"], 2)
        self.assertEqual(result["JSR_ABS_LONG"]["first_matches"][0]["target_hex"], "0x00001234")
        self.assertTrue(result["JSR_ABS_LONG"]["first_matches"][0]["target_within_4MiB"])
        self.assertEqual(result["RTS"]["count"], 1)

    def test_odd_opcode_offset_is_not_m68k_aligned(self):
        result = scan_68k_pairs(b"\x00\x4e\xb9\x00\x00\x12\x34")
        self.assertEqual(result["JSR_ABS_LONG"]["count"], 0)


if __name__ == "__main__":
    unittest.main()
