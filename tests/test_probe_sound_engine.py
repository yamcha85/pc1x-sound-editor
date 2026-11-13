import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from probe_sound_engine import decode_stream, encode_stream, diff_stats


class TestTransportPacking(unittest.TestCase):
    def test_bitstream_roundtrip(self):
        for order in ("msb", "lsb"):
            for length in (1, 2, 3, 6, 7, 8, 15, 64, 65536):
                with self.subTest(order=order, length=length):
                    source = bytes(((i * 251 + 37) & 255) for i in range(length))
                    midi = encode_stream(source, order)
                    self.assertTrue(all(n < 128 for n in midi))
                    result, bits, pad = decode_stream(midi, order)
                    self.assertEqual(source, result)
                    self.assertLess(bits, 7)
                    self.assertEqual(pad, 0)
                    self.assertEqual(diff_stats(midi, encode_stream(result, order))["mismatches"], 0)

    def test_nonzero_padding_detected(self):
        source = bytes(range(9))
        midi = bytearray(encode_stream(source, "msb"))
        midi[-1] |= 1  # introduce nonzero padding bit
        recovered, bits, leftover = decode_stream(bytes(midi), "msb")
        self.assertEqual(source, recovered)
        self.assertNotEqual(leftover, 0)

    def test_invalid_byte(self):
        with self.assertRaises(ValueError):
            decode_stream(b"\x81", "msb")


if __name__ == "__main__":
    unittest.main()
