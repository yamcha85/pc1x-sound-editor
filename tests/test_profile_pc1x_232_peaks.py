import unittest
from tools.profile_pc1x_232_peaks import describe_peak

class TestMotifProfiler(unittest.TestCase):
    def test_exact_repeated_record_count(self):
        pattern=bytes(range(232))
        record=b"\x00"*14+pattern+pattern+pattern+b"\x01"
        report=describe_peak(record,14)
        self.assertEqual(report["exactly_identical_full_232byte_consecutive_records"],3)
        self.assertEqual(report["fraction_equal_to_next_full_232"],1)
        self.assertEqual(report["unique_byte_values"],232)
        self.assertEqual(report["longest_exact_occurrence_count_within_block"],3)
