import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from inspect_official_readme import summarize_html
from analyze_pc2_examples import cluster_sizes, stable_header_bytes


class TestOfflineResearch(unittest.TestCase):
    def test_readme_summary_discards_scripts(self):
        result=summarize_html("<h1>Version 2.02</h1><script>soundware secret</script>"
                              "<p>Soundware updates and Program contents</p>")
        self.assertEqual(result["keyword_coverage"]["soundware"]["matching_blocks"],1)
        self.assertTrue(any("Soundware" in x for x in result["keyword_coverage"]["soundware"]["excerpts"]))

    def test_program_size_clusters(self):
        data=[625,627,623,888,890,889,1153,1156,1418,1422]
        groups=cluster_sizes(data)
        self.assertEqual([g["count"] for g in groups],[3,3,2,2])
        self.assertEqual([g["median"] for g in groups],[625,889,1154.5,1420])

    def test_constant_header(self):
        msgs=[bytes.fromhex("f0 07 00 78 09 01 f7"),
              bytes.fromhex("f0 07 00 78 09 02 f7")]
        self.assertEqual([v["offset"] for v in stable_header_bytes(msgs)],[0,1,2,3,4,6])


if __name__ == "__main__":
    unittest.main()
