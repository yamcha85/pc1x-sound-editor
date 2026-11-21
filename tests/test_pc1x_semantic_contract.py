"""Synthetic-only checks for semantic-contract v1. Run: python -m unittest tests.test_pc1x_semantic_contract -v"""
import copy
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class SemanticContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import jsonschema
        cls.schema = json.loads((ROOT / "schemas/pc1x-semantic-contract-v1.schema.json").read_text())
        cls.example = json.loads((ROOT / "schemas/examples/pc1x-semantic-contract-v1-synthetic.json").read_text())
        jsonschema.Draft202012Validator.check_schema(cls.schema)
        cls.validator = jsonschema.Draft202012Validator(cls.schema)

    def assert_invalid(self, data):
        self.assertTrue(list(self.validator.iter_errors(data)))

    def test_unknown_only_valid(self):
        self.assertFalse(list(self.validator.iter_errors(self.example)))

    def test_writable_true_rejected(self):
        data = copy.deepcopy(self.example)
        data["parameters"][0]["capability"]["writable"] = True
        self.assert_invalid(data)

    def test_unknown_cannot_smuggle_value(self):
        data = copy.deepcopy(self.example)
        data["parameters"][0]["unit"]["value"] = "Hz"
        self.assert_invalid(data)

    def test_known_requires_evidence(self):
        data = copy.deepcopy(self.example)
        data["parameters"][0]["unit"] = {"status": "known", "value": "Hz", "evidence": []}
        self.assert_invalid(data)

    def test_unknown_algorithm_cannot_infer_applicability(self):
        data = copy.deepcopy(self.example)
        data["parameters"][0]["algorithm_applicability"] = {"status": "known", "algorithms": ["1"], "evidence": []}
        self.assert_invalid(data)

    def test_extra_metadata_rejected(self):
        data = copy.deepcopy(self.example)
        data["parameters"][0]["unverified_edit_offset"] = 474
        self.assert_invalid(data)

if __name__ == "__main__":
    unittest.main()
