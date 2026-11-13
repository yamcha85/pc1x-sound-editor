import unittest
from tools.probe_pc1x_flash_integrity import integrity_observations

def sample_frame(n):
    index=32*n
    lead=(b"\xf0\x07\x00\x30\x01\x04\x02"+b"\x00"*3+
          bytes([(index>>14)&127,(index>>7)&127,index&127])+b"\x00"*6)
    return lead+b"\x00"*74899+b"\xf7"

class TestPC1XIntegrity(unittest.TestCase):
    def test_zero_payload_repacketization(self):
        report=integrity_observations([sample_frame(1),sample_frame(2)])
        self.assertEqual(report["unique_frames"],2)
        self.assertEqual(report["padding_bit_counts"],{"0":2})
        self.assertTrue(report["repack_only_differs_in_last_packed_byte"])
