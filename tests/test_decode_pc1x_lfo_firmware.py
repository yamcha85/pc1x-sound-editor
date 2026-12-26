import unittest

from tools.decode_pc1x_lfo_firmware import LfoDecoder, _decode_tag, _layers


class LfoDecoderTest(unittest.TestCase):
    def test_program_prefix_cannot_be_counted_as_a_layer(self):
        prefix = bytes([21]) + bytes(7)
        layer = bytes([9]) + bytes(15)
        record = bytes(5) + bytes([2]) + prefix + layer + prefix + layer + bytes(1)
        self.assertEqual([{21: prefix}, {}], _layers(record, {9: 16, 21: 8}))

    def test_conditional_and_static_results(self):
        for tag, status in [(20, "static"), (21, "conditional")]:
            raw = bytes([tag, 0, 0, 0, 1, 3, 4, 0])
            result = _decode_tag(raw, {4: "Example"}, [-100, -90])
            self.assertEqual(status, result["status"])
            self.assertEqual(49152, result["phase_word"])
            self.assertEqual(11, result["compiled_difference_word"])
            self.assertIsNone(result["frequency_hz"])
            reversed_pair = bytes([tag, 0, 0, 1, 0, 3, 4, 0])
            result = _decode_tag(reversed_pair, {4: "Example"}, [-100, -90])
            self.assertEqual(65526, result["compiled_difference_word"])
        self.assertEqual({"status": "absent"}, _decode_tag(None, {}, []))

    def test_rejects_unknown_shapes_and_rates(self):
        raw = bytes([20, 0, 0, 0, 1, 0, 4, 0])
        with self.assertRaises(ValueError):
            _decode_tag(raw, {}, [0, 1])
        with self.assertRaises(ValueError):
            _decode_tag(raw, {4: "Example"}, [0])
        with self.assertRaises(ValueError):
            LfoDecoder(b"", b"")
