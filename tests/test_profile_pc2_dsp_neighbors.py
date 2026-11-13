import unittest
from tools.profile_pc2_dsp_neighbors import layer_samples, summarize

class TestDSPNeighborhoodProfiler(unittest.TestCase):
    def test_variable_184_and_group_by_183(self):
        a=bytearray(522)
        b=bytearray(522)
        a[290+183]=2
        b[290+183]=2
        a[290+184]=0xf4
        b[290+184]=0
        samples=layer_samples([{"name":"A","data":bytes(a)},
                               {"name":"B","data":bytes(b)}])
        self.assertEqual(len(samples),2)
        report=summarize(samples)
        self.assertEqual(report["offsets"]["183"]["distinct_values"],1)
        self.assertEqual(report["offsets"]["184"]["distinct_values"],2)
        self.assertEqual(report["grouped_by_relative_offset_183"][0]
                         ["different_following_184_values"],2)

    def test_unknown_size_is_excluded(self):
        self.assertEqual(layer_samples([{"name":"Other","data":bytes(1306)}]),[])
        with self.assertRaises(ValueError):
            summarize([])
