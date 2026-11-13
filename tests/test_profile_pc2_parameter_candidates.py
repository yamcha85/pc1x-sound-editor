import unittest
from tools.profile_pc2_parameter_candidates import (
    changed_ranges, closest_pairs, variability_summary,
)


class TestPC2FieldCandidates(unittest.TestCase):
    def test_byte_diff_ranges(self):
        self.assertEqual(changed_ranges([1,2,3,7,8,11]),[[1,3],[7,8],[11,11]])
        self.assertEqual(changed_ranges([]),[])

    def test_similar_object_ranking(self):
        examples=[
            {"name":"A","size":522,"data":bytes([0])*522},
            {"name":"B","size":522,"data":bytes([0])*521+b"\x01"},
            {"name":"C","size":522,"data":bytes([3])*522}
        ]
        nearest=closest_pairs(examples, count=1)[0]
        self.assertEqual((nearest["first_program"],nearest["second_program"]),("A","B"))
        self.assertEqual(nearest["first_changed_offsets"],[521])

    def test_290_232_variability_model(self):
        examples=[
            {"name":"one","size":522,"data":bytes([0])*522},
            {"name":"two","size":754,"data":bytes([1])*754},
        ]
        stats=variability_summary(examples)
        self.assertEqual(stats["model_objects"],2)
        self.assertEqual(stats["candidate_layer_232"]["observations"],3)


if __name__=="__main__":
    unittest.main()
