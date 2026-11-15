"""Evidence-backed parameter catalog must never silently enable PC1X editing."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_pc1x_parameter_registry import create_registry

class ParameterRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matrix = json.loads((ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json").read_text(encoding="utf-8"))

    def test_all_candidate_fields_visible_but_none_editable(self):
        registry = create_registry(self.matrix)
        self.assertEqual(registry["candidate_count"], len(self.matrix["fields"]))
        self.assertEqual(registry["candidate_count"], 56)
        self.assertEqual(registry["writable_count"], 0)
        self.assertEqual({f["id"] for f in registry["parameters"]},
                         {f["id"] for f in self.matrix["fields"]})
        self.assertTrue(all(f["access"]["mode"] == "candidate_read_only" for f in registry["parameters"]))
        self.assertTrue(all(not f["access"]["can_stage_edit"] and not f["access"]["can_transmit"]
                            and not f["access"]["can_export_installable"] for f in registry["parameters"]))

    def test_no_verified_units_or_inferred_range(self):
        registry = create_registry(self.matrix)
        for entry in registry["parameters"]:
            self.assertIsNone(entry["value_constraints"]["valid_write_range"])
            self.assertIsNone(entry["value_constraints"]["units_verified_pc1x"])
            self.assertIsNone(entry["value_constraints"]["enum_verified_pc1x"])

    def test_keymap_candidate_offsets_and_provenance_preserved(self):
        keymap = next(f for f in create_registry(self.matrix)["parameters"]
                      if f["id"] == "keymap_id_candidate")
        self.assertEqual(keymap["location"]["candidate_offsets_per_layer"][0], [452, 453])
        self.assertIn("EDITOR_PC2", keymap["evidence"]["levels"])
        self.assertNotEqual(keymap["access"]["mode"], "device_write_verified")

    def test_future_allowlist_must_be_reviewed(self):
        modified = copy.deepcopy(self.matrix)
        modified["general_android_write_allowlist"] = ["keymap_id_candidate"]
        with self.assertRaises(ValueError):
            create_registry(modified)

    def test_unreviewed_field_cannot_promote_itself(self):
        modified = copy.deepcopy(self.matrix)
        modified["fields"][0]["edit_allowed_in_android_general"] = True
        with self.assertRaises(ValueError):
            create_registry(modified)

    def test_duplicates_rejected(self):
        modified = copy.deepcopy(self.matrix)
        modified["fields"][1]["id"] = modified["fields"][0]["id"]
        with self.assertRaises(ValueError):
            create_registry(modified)

    def test_contract_schemas_are_well_formed_and_explicitly_no_device_execution(self):
        registry_schema = json.loads((ROOT / "schemas/pc1x-parameter-registry.schema.json").read_text())
        patch_schema = json.loads((ROOT / "schemas/pc1x-ai-parameter-patch.schema.json").read_text())
        self.assertEqual(registry_schema["properties"]["instrument"]["const"],
                         "Kurzweil PC1X internal sound engine")
        self.assertEqual(patch_schema["properties"]["mode"]["const"], "dry_run")
        self.assertEqual(patch_schema["properties"]["changes"]["type"], "array")

if __name__ == "__main__":
    unittest.main()
