"""Synthetic invariant checks for PC1X semantic contract (no device access)."""
import copy
import unittest
from tools.validate_pc1x_semantic_invariants import validate_semantic_invariants

BASE = {"device": {"model": "Kurzweil PC1X", "os_version": "1.01"}, "parameters": [{"id": "synthetic", "context": {"model": "Kurzweil PC1X", "os_version": "1.01", "program": None, "layer": 1}, "domain": {"status": "unknown"}}]}

class SemanticInvariantTests(unittest.TestCase):
    def test_unknown_is_safe(self):
        self.assertEqual(validate_semantic_invariants(copy.deepcopy(BASE)), [])

    def test_duplicate_context_rejected(self):
        doc = copy.deepcopy(BASE)
        doc["parameters"].append(copy.deepcopy(doc["parameters"][0]))
        self.assertIn("duplicate", str(validate_semantic_invariants(doc)))

    def test_os_mismatch_rejected(self):
        doc = copy.deepcopy(BASE)
        doc["parameters"][0]["context"]["os_version"] = "2.02"
        self.assertIn("mismatch", str(validate_semantic_invariants(doc)))

    def test_inverted_range_rejected(self):
        doc = copy.deepcopy(BASE)
        doc["parameters"][0]["domain"] = {"status": "known", "kind": "integer_range", "minimum": 10, "maximum": 2}
        self.assertIn("exceeds", str(validate_semantic_invariants(doc)))

    def test_fractional_integer_range_rejected(self):
        doc = copy.deepcopy(BASE)
        doc["parameters"][0]["domain"] = {"status": "known", "kind": "integer_range", "minimum": 1.5, "maximum": 2}
        self.assertIn("integer bounds", str(validate_semantic_invariants(doc)))

if __name__ == "__main__":
    unittest.main()
