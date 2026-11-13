import unittest
from tools.scan_pc1x_layer_periodicity import contrast, pair_similarity, motif_quality, diverse_enough

class TestLayerPeriodicity(unittest.TestCase):
    def test_232_stride_stronger_than_neighbors(self):
        record=bytes(((i*19+73)&255) for i in range(232))
        # Two equal candidate records after a 290-byte prefix, as in a PC2 example.
        obj=b"\x00"*290+record+record
        observed=contrast(obj,290)
        self.assertEqual(observed["same_byte_fraction_at_232"],1)
        self.assertGreater(observed["delta_over_231_233"],0.9)
        self.assertGreater(observed["delta_over_best_control"],0.9)

    def test_alternating_values_rejected_as_false_positive(self):
        pattern=bytes([0x80,0x22])*116
        self.assertFalse(diverse_enough(motif_quality(pattern)))
        self.assertEqual(contrast(pattern*3,0)["delta_over_best_control"],0)
        complex_record=bytes(range(232))
        self.assertTrue(diverse_enough(motif_quality(complex_record)))

    def test_short_payload_rejected(self):
        with self.assertRaises(ValueError):
            pair_similarity(b"\x00"*100,0,232)
