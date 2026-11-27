import unittest

from tools.pc1x_discovery.krz_geometry_crosscheck import geometry


class GeometryCrosscheckTests(unittest.TestCase):
    def setUp(self):
        self.image = bytearray(100)
        for position, tag in ((4, 0x40), (36, 0x50), (52, 0x51), (68, 0x52)):
            self.image[position] = tag
        self.case = {"rom": 65536, "block": 4, "inputs": [6, 7],
                     "program": 1, "partition": "anchor"}
        self.layouts = {1: {"partition": "anchor", "expected": [36], "predicted": [36]}}

    def test_valid_anchored_geometry(self):
        self.assertTrue(geometry(self.image, self.case, self.layouts))

    def test_shifted_input_rejected(self):
        with self.assertRaises(ValueError):
            geometry(self.image, dict(self.case, inputs=[7, 8]), self.layouts)

    def test_wrong_tag_and_wrong_partition(self):
        self.image[52] = 0
        self.assertFalse(geometry(self.image, self.case, self.layouts))
        with self.assertRaises(ValueError):
            geometry(self.image, dict(self.case, partition="holdout"), self.layouts)


if __name__ == "__main__":
    unittest.main()
