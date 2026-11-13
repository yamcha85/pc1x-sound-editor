import unittest
from tools.scan_pc1x_layer_periodicity import contrast, pair_similarity

class TestLayerPeriodicity(unittest.TestCase):
    def test_232_stride_stronger_than_neighbors(self):
        record=bytes(((i*19+73)&255) for i in range(232))
        # Two equal candidate records after a 290-byte prefix, as in a PC2 example.
        obj=b"\x00"*290+record+record
        observed=contrast(obj,290)
        self.assertEqual(observed["same_byte_fraction_at_232"],1)
        self.assertGreater(observed["delta_over_231_233"],0.9)

    def test_short_payload_rejected(self):
        with self.assertRaises(ValueError):
            pair_similarity(b"\x00"*100,0,232)
