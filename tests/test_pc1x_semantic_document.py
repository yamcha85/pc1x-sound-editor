"""End-to-end offline semantic validator tests (synthetic only)."""
import copy
import json
import unittest
from pathlib import Path
from tools.validate_pc1x_semantic_document import validate_document

ROOT = Path(__file__).resolve().parents[1]

class SemanticDocumentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import jsonschema
        cls.schema = json.loads((ROOT / "schemas/pc1x-semantic-contract-v1.schema.json").read_text(encoding="utf-8"))
        cls.example = json.loads((ROOT / "schemas/examples/pc1x-semantic-contract-v1-synthetic.json").read_text(encoding="utf-8"))

    def test_valid_unknown_fixture(self):
        self.assertEqual(validate_document(self.example, self.schema), [])

    def test_reject_writable_even_if_otherwise_valid(self):
        data = copy.deepcopy(self.example)
        data["parameters"][0]["capability"]["writable"] = True
        self.assertTrue(validate_document(data, self.schema))

    def test_reject_duplicate_context_even_when_schema_valid(self):
        data = copy.deepcopy(self.example)
        data["parameters"].append(copy.deepcopy(data["parameters"][0]))
        self.assertIn("duplicate", str(validate_document(data, self.schema)))

    def test_reject_os_mismatch_even_when_schema_valid(self):
        data = copy.deepcopy(self.example)
        data["parameters"][0]["context"]["os_version"] = "2.02"
        self.assertIn("mismatch", str(validate_document(data, self.schema)))

    def test_reject_inverted_known_domain(self):
        data = copy.deepcopy(self.example)
        data["parameters"][0]["domain"] = {"status":"known","kind":"integer_range","minimum":4,"maximum":1,"evidence":["synthetic"]}
        self.assertIn("exceeds", str(validate_document(data, self.schema)))

if __name__ == "__main__":
    unittest.main()
