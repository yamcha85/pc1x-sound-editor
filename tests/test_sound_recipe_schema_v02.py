import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "sound-recipe-schema-v0.2.json"


def valid_recipe():
    return {
        "schema_version": "0.2",
        "target": {"model": "Kurzweil PC1X", "os_version": "unverified-claim"},
        "name": "Synthetic recipe",
        "installability": "research_only",
        "source_program": {"sha256": "a" * 64, "layer_count": 2},
        "parameters": [
            {
                "id": "synthetic.candidate",
                "value": 42,
                "evidence_status": "hypothesis",
                "layer_index": 1,
            }
        ],
        "evidence": ["synthetic-test-fixture"],
    }


class SoundRecipeSchemaV02Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(cls.schema)
        cls.validator = Draft202012Validator(cls.schema)

    def test_synthetic_v02_recipe_is_valid(self):
        self.assertEqual([], list(self.validator.iter_errors(valid_recipe())))

    def test_source_hash_and_layer_count_are_required_and_bounded(self):
        invalid_recipes = []
        missing_hash = valid_recipe()
        del missing_hash["source_program"]["sha256"]
        invalid_recipes.append(missing_hash)

        invalid_hash = valid_recipe()
        invalid_hash["source_program"]["sha256"] = "A" * 64
        invalid_recipes.append(invalid_hash)

        missing_count = valid_recipe()
        del missing_count["source_program"]["layer_count"]
        invalid_recipes.append(missing_count)

        invalid_count = valid_recipe()
        invalid_count["source_program"]["layer_count"] = 5
        invalid_recipes.append(invalid_count)

        for recipe in invalid_recipes:
            with self.subTest(recipe=recipe):
                self.assertTrue(list(self.validator.iter_errors(recipe)))

    def test_layer_index_is_required_integer_and_bounded(self):
        missing = valid_recipe()
        del missing["parameters"][0]["layer_index"]
        self.assertTrue(list(self.validator.iter_errors(missing)))

        for bad_index in (-1, 4, 1.5):
            recipe = valid_recipe()
            recipe["parameters"][0]["layer_index"] = bad_index
            with self.subTest(layer_index=bad_index):
                self.assertTrue(list(self.validator.iter_errors(recipe)))

    def test_only_research_only_and_closed_objects_are_allowed(self):
        for installability in ("candidate_unverified", "validated_program_sysex"):
            recipe = valid_recipe()
            recipe["installability"] = installability
            with self.subTest(installability=installability):
                self.assertTrue(list(self.validator.iter_errors(recipe)))

        root_extra = valid_recipe()
        root_extra["raw_bytes"] = "00"
        self.assertTrue(list(self.validator.iter_errors(root_extra)))

        source_extra = valid_recipe()
        source_extra["source_program"]["program_identity"] = "not-a-binding"
        self.assertTrue(list(self.validator.iter_errors(source_extra)))

        parameter_extra = valid_recipe()
        parameter_extra["parameters"][0]["raw_offset"] = 60
        self.assertTrue(list(self.validator.iter_errors(parameter_extra)))

    def test_v01_document_is_not_accepted_as_v02(self):
        recipe = copy.deepcopy(valid_recipe())
        recipe["schema_version"] = "0.1"
        self.assertTrue(list(self.validator.iter_errors(recipe)))


if __name__ == "__main__":
    unittest.main()
