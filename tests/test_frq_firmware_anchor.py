import unittest

from tools.pc1x_discovery.frq_firmware_anchor import occurrences, representations, scan


class FrqFirmwareAnchorTests(unittest.TestCase):
    def setUp(self):
        self.table = list(range(-127, 128))
        self.patterns = representations(self.table)

    def test_full_injection_and_nested_half_not_double_counted(self):
        for width in (16, 32):
            signature = self.patterns[f"be{width}_full"][0]
            result, _ = scan(b"\0\0" + signature + b"\0\0", self.patterns)
            self.assertEqual(result["representations"][f"be{width}_full"]["matches"], 1)
            half = result["representations"][f"be{width}_nonnegative"]
            self.assertEqual(half["matches"], 1)
            self.assertEqual(half["nested_in_full"], 1)
            self.assertEqual(result["independent_candidates"], 1)
            self.assertTrue(all(r["swapped_matches"] == 0 for r in result["representations"].values()))

    def test_truncated_odd_and_boundary_are_not_matches(self):
        pattern = self.patterns["be16_full"][0]
        self.assertEqual(occurrences(pattern[:-1], pattern), [])
        self.assertEqual(occurrences(b"x" + pattern, pattern), [])
        self.assertEqual(occurrences(b"xx" + pattern, pattern, 0, len(pattern)), [])
        self.assertEqual(occurrences(b"xx" + pattern, pattern[:24]), [2])
        self.assertEqual(occurrences(b"xx" + pattern[:24], pattern), [])

    def test_swapped_control_is_separately_detected(self):
        original, control = self.patterns["be16_full"]
        self.assertNotEqual(original, control)
        result, _ = scan(b"xx" + control, self.patterns)
        self.assertEqual(result["representations"]["be16_full"]["matches"], 0)
        self.assertEqual(result["representations"]["be16_full"]["swapped_matches"], 1)


if __name__ == "__main__":
    unittest.main()
