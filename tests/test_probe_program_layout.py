import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from probe_program_layout import investigate_header_variants, find_terms


class TestProgramLayout(unittest.TestCase):
    def test_length_group_header_correlation(self):
        data=[]
        for group,size in [(1,620),(2,886),(3,1150),(4,1417)]:
            for i in range(4):
                m=bytearray([0]* (size+i))
                m[0]=0xf0
                m[1]=0x07
                m[3]=group
                m[8]=i+1
                m[-1]=0xf7
                data.append(bytes(m))
        result=investigate_header_variants(data,maximum=16)
        self.assertEqual(len(result["size_clusters"]),4)
        self.assertTrue(any(x["offset"]==3 and x["per_size_group_hex"]==
                            ["01","02","03","04"] for x in result["candidate_positions"]))

    def test_case_insensitive_names(self):
        hits=find_terms(b"\x00My SUN SPOT LEAD test\x00",("Sun Spot","Missing"))
        self.assertEqual(hits,[{"term":"Sun Spot","byte_offset":3}])


if __name__=="__main__":
    unittest.main()
