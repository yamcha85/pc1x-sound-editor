import unittest
from tools.match_pc1x_pc2_fingerprints import sample_fingerprints, search_candidates


class TestPC1XProgramFingerprinting(unittest.TestCase):
    def test_high_complexity_sample_and_search(self):
        raw=bytes(range(64))
        samples=sample_fingerprints(raw,size=24)
        self.assertTrue(samples)
        item={"source":"synthetic","program":"X","offset":samples[0][0],
              "data":samples[0][1]}
        found=search_candidates([item],{"msb":b"\xff"*19+raw+b"\x00"*8})
        self.assertEqual(found[0]["firmware_offset"],19+item["offset"])

    def test_zero_padding_ignored(self):
        self.assertEqual(sample_fingerprints(b"\x00"*1024,size=24),[])


if __name__=="__main__":
    unittest.main()
