import unittest

from tools.decode_pc1x_fx_firmware import FxDecoder, _display, _fraction, _parameter
from tools.decode_pc1x_fx_firmware import _read_program_fx, decode_program_fx


class FirmwareFxTest(unittest.TestCase):
    def test_program_rejects_bad_frame_layout_and_inconsistent_routing(self):
        with self.assertRaises(ValueError):
            decode_program_fx(None, bytes(1218))
        body = bytearray(1218)
        body[0], body[40], body[55] = 8, 65, 2
        with self.assertRaisesRegex(ValueError, "Inconsistent"):
            _read_program_fx(None, body)
        body[55] = 0
        with self.assertRaisesRegex(ValueError, "routing"):
            _read_program_fx(None, body)

    def test_rejects_unpinned_input(self):
        with self.assertRaises(ValueError):
            FxDecoder(bytes(128))

    def test_signed_and_unsigned_descriptor_limits(self):
        row = bytearray(20)
        row[14:] = b"Value\0"
        row[4:7] = bytes([156, 100, 206])
        _, signed = _parameter(row, 0, len(row))
        self.assertEqual((-100, 100, -50), (signed.minimum, signed.maximum, signed.default))
        row[4:7] = bytes([0, 255, 200])
        _, unsigned = _parameter(row, 0, len(row))
        self.assertEqual((0, 255, 200), (unsigned.minimum, unsigned.maximum, unsigned.default))
        row[5] = 100
        with self.assertRaises(ValueError):
            _parameter(row, 0, len(row))

    def test_special_codes_and_scale(self):
        self.assertEqual("Inf", _display(b"", 61, 44))
        self.assertEqual("System", _display(b"", 53, 0))
        self.assertEqual("Off", _display(b"", 49, -128))
        self.assertEqual("-48.0", _display(b"", 49, -96))
        self.assertEqual("-47.5", _display(b"", 49, -95))
        self.assertEqual("1.50", _display(b"", 12, 30))
        self.assertEqual("1 1/24", _fraction(25))
        self.assertEqual("5 2/24", _fraction(121))
        self.assertEqual("32", _fraction(254))
