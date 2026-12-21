import copy
import unittest

from tools.pc1x_discovery.pc1x_hardware_map import (
    classify_address,
    load_hardware_map,
)


class PC1XHardwareMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hardware_map = load_hardware_map()

    def test_all_chip_select_regions_classify_both_half_open_boundaries(self):
        regions = self.hardware_map["regions"]
        ids = [region["id"] for region in regions]
        self.assertEqual(len(ids), len(set(ids)))
        ordered = sorted(regions, key=lambda row: row["address_range"]["start"])
        for previous, current in zip(ordered, ordered[1:]):
            self.assertLessEqual(
                previous["address_range"]["end_exclusive"],
                current["address_range"]["start"],
            )
        for region in regions:
            start = region["address_range"]["start"]
            end = region["address_range"]["end_exclusive"]
            with self.subTest(region=region["id"]):
                self.assertEqual(classify_address(start, self.hardware_map), region["id"])
                self.assertEqual(classify_address(end - 1, self.hardware_map), region["id"])
                if start:
                    self.assertNotEqual(classify_address(start - 1, self.hardware_map), region["id"])
                self.assertNotEqual(classify_address(end, self.hardware_map), region["id"])

    def test_gaps_and_unmodeled_asic_subwindows_remain_unknown(self):
        for address in (0x480000, 0x500000, 0x620000):
            with self.subTest(address=address):
                self.assertIsNone(classify_address(address, self.hardware_map))
        asic = next(row for row in self.hardware_map["regions"] if row["id"] == "asic-cs8")
        self.assertEqual(
            [row["output"] for row in asic["decoder_outputs"]],
            ["Y0", "Y1", "Y2", "Y3"],
        )
        self.assertTrue(all(row["input_combination"] == "UNKNOWN" for row in asic["decoder_outputs"]))

    def test_classifier_rejects_invalid_address_types_and_bounds(self):
        for address in (True, 1.5, "0x400000", -1, 1 << 24):
            with self.subTest(address=address), self.assertRaises(ValueError):
                classify_address(address, self.hardware_map)

    def test_overlapping_regions_fail_closed(self):
        duplicated = copy.deepcopy(self.hardware_map)
        duplicate = copy.deepcopy(duplicated["regions"][0])
        duplicate["id"] = "ambiguous-copy"
        duplicated["regions"].append(duplicate)
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            classify_address(0, duplicated)

    def test_invalid_map_ranges_fail_closed(self):
        malformed = copy.deepcopy(self.hardware_map)
        malformed["regions"][0]["address_range"]["start"] = True
        with self.assertRaisesRegex(ValueError, "invalid address range"):
            classify_address(0, malformed)

    def test_chip_select_access_width_and_unknown_jumper_are_explicit(self):
        self.assertEqual(self.hardware_map["cpu_bus"]["access_width_bits"], 16)
        self.assertEqual(self.hardware_map["scope"]["physical_jumper_j2"], "UNKNOWN")
        self.assertEqual(self.hardware_map["scope"]["os_1_01_address_map"], "UNKNOWN")
        for region in self.hardware_map["regions"]:
            self.assertEqual(region["cpu_access"]["width_bits"], 16)


if __name__ == "__main__":
    unittest.main()
