import unittest

from tools.pc1x_discovery import pc1x_parameter_gate as gate


class ParameterGateTests(unittest.TestCase):
    def test_volatile_variant_changes_exactly_one_bounded_byte_and_is_reversible(self):
        image = gate.note.cpu.Image(bytes(range(20)), 0x10000, ((0x10004, 0x10012),))
        record = (0x10006, 0x10010)
        altered = gate.variant(image, 0x10007, 255, record)
        self.assertEqual([i for i, pair in enumerate(zip(image.data, altered.data, strict=True))
                          if pair[0] != pair[1]], [7])
        self.assertEqual(image.data, bytes(range(20)))
        self.assertEqual(gate.variant(altered, 0x10007, 7, record).data, image.data)
        for address, value, bounds in ((0x10004, 1, record), (0x10007, 7, record),
                                       (0x10007, 3, (0x10000, 0x10010))):
            with self.assertRaises(ValueError):
                gate.variant(image, address, value, bounds)

    def test_real_samples_and_synthetic_controls_are_distinguished(self):
        image = gate.note.cpu.Image(bytes([0, 1, 128, 0]), 0x10000)
        groups = [("same", [0x10001]), ("other", [0x10002])]
        self.assertEqual(gate.other_sample(image, 0x10000, groups), (1, "same"))
        self.assertEqual(gate.other_sample(image, 0x10000, groups, distinguish_sign=True), (128, "other"))
        self.assertEqual(gate.other_sample(image, 0x10000, [("same", [0x10003])]), (1, "synthetic_bit_control"))

    def test_witnesses_require_distinct_records_and_a_holdout(self):
        cases = [dict(partition=p, program=n, length=10+n)
                 for n, p in enumerate(("anchor", "discovery", "holdout"))]
        self.assertEqual(gate.choose_witnesses(cases), cases)
        with self.assertRaisesRegex(ValueError, "holdout"):
            gate.choose_witnesses(cases[:2] + [dict(cases[2], length=cases[1]["length"])])
