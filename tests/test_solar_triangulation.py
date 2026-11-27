import unittest

from tools.pc1x_discovery.solar_triangulation import compare, groups, pc2_record


class SolarTriangulationTests(unittest.TestCase):
    def test_comparison_counts_all_three_selector_positions(self):
        a = [bytes(48) for _ in range(4)]
        b = list(a)
        modified = bytearray(b[0])
        modified[17] = 1
        modified[33] = 2
        modified[5] = 3
        b[0] = bytes(modified)
        result = compare(a, b)
        self.assertEqual(result["groups_exact"], 3)
        self.assertEqual(result["selector_differences"], 2)
        self.assertEqual(result["other_differences"], 1)
        self.assertTrue(compare(a[:3], b)["status"].startswith("UNKNOWN"))

    def test_group_detection_rejects_truncated_group(self):
        self.assertEqual(groups(b"\x50" + bytes(15) + b"\x51" + bytes(15) + b"\x52"), ([], []))

    def test_pc2_chain_bounds_and_unique_identity(self):
        records = []
        for number in range(1, 129):
            name = b"Stereo Grand" if number == 1 else b"Solar Lead" if number == 81 else f"P{number}".encode()
            size = 6 + len(name) + 1
            records.append((0xa800 + number).to_bytes(2, "big") + size.to_bytes(2, "big") + b"\0\0" + name + b"\0")
        image = b"".join(records) + b"\xaa"
        number, offset, record = pc2_record(image)
        self.assertEqual(number, 81)
        self.assertEqual(offset, sum(map(len, records[:80])))
        self.assertEqual(len(record), len(records[80]))
        with self.assertRaises(ValueError):
            pc2_record(image[:-1] + b"\xab")


if __name__ == "__main__":
    unittest.main()
