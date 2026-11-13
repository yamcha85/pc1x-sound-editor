import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from triage_firmware import pack_seven_bit, unpack_seven_bit


class TestSevenBitHypotheses(unittest.TestCase):
    def test_all_packings_roundtrip(self):
        raw = bytes([0, 127, 128, 255, 85, 170, 52, 18, 255, 0, 128])
        for position in ("first", "last"):
            for order in ("lsb", "msb"):
                with self.subTest(position=position, order=order):
                    packed = pack_seven_bit(raw, position, order)
                    self.assertTrue(all(n < 128 for n in packed))
                    self.assertEqual(raw, unpack_seven_bit(packed, position, order))

    def test_incomplete_group_rejected(self):
        with self.assertRaises(ValueError):
            unpack_seven_bit(b"\x01", "first", "lsb")


if __name__ == "__main__":
    unittest.main()
