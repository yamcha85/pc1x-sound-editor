import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_parameter_gap_inventory


class ParameterDiscoveryInventoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.historical_paths = (
            ROOT / "coordination/results/PC1X-047/REPORT.md",
            ROOT / "coordination/results/PC1X-047/parameter-gap-inventory.json",
        )
        cls.historical_bytes = {path: path.read_bytes() for path in cls.historical_paths}
        cls.temporary = tempfile.TemporaryDirectory(prefix="pc1x-047-inventory-")
        output = Path(cls.temporary.name) / "PC1X-047"
        build_parameter_gap_inventory.build(output_dir=output)
        cls.inventory = json.loads((output / "parameter-gap-inventory.json").read_text(encoding="utf-8"))
        cls.atlas = json.loads((ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json").read_text(encoding="utf-8"))
        cls.proof = json.loads((ROOT / "evidence/pc1x-field-proof-cards-v0.1.json").read_text(encoding="utf-8"))
        cls.allow = json.loads((ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_temporary_build_preserves_historical_git_artifacts(self):
        for path, original in self.historical_bytes.items():
            self.assertEqual(original, path.read_bytes(), str(path))

    def test_groups_cover_each_source_field_once(self):
        ids = [field_id for group in self.inventory["groups"] for field_id in group["field_ids"]]
        source_ids = [field["id"] for field in self.atlas["fields"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertCountEqual(ids, source_ids)
        self.assertCountEqual(ids, [card["id"] for card in self.proof["cards"]])
        self.assertCountEqual(ids, [field["id"] for field in self.allow["fields"]])

    def test_sources_and_context_are_explicit(self):
        for group in self.inventory["groups"]:
            for source in group["source_ref"].values():
                self.assertTrue((ROOT / source).is_file(), source)
            self.assertTrue(group["context_source"])
            self.assertTrue(group["missing_evidence"])
            self.assertTrue(group["observed_vs_hypothesized"]["evidence_tiers_present"])

    def test_no_field_is_promoted_to_writable(self):
        self.assertEqual([], self.allow["general_android_write_allowlist"])
        self.assertEqual(0, self.inventory["coverage"]["general_android_writable_fields"])
        for group in self.inventory["groups"]:
            self.assertFalse(group["write_status"]["general_android_allowlist"])
            self.assertEqual(0, group["write_status"]["writable_count"])

    def test_os202_primary_context_preserves_catalog_scope_and_candidate_ids(self):
        context = self.proof["contextual_evidence"]["pc1x_os202_primary"]
        self.assertEqual((context["os_version"], context["access"]), ("2.02", "read_only_structural"))
        for name in ("device_read_verified", "ordinary_user_program_layout_verified", "write_authorized"):
            self.assertIs(context[name], False)
        self.assertEqual(context["verified_semantic_fields"], 0)
        atlas_file = ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json"
        digest = hashlib.sha256(atlas_file.read_text(encoding="utf-8").encode("utf-8")).hexdigest()
        self.assertEqual(context["atlas_sha256"], digest)
        sources = {name: json.loads((ROOT / path).read_bytes()) for name, path in context["sources"].items()}
        provenance = sources["rom_provenance"]
        self.assertEqual(context["archive_sha256"], provenance["source_sha256"]["archive"])
        self.assertEqual(context["decoded_image_sha256"], provenance["source_sha256"]["decoded_image"])
        mining = sources["factory_mining"]["coverage"]
        holdout = provenance["native_loader"]["traversal"]["holdout"]
        controls = provenance["factory_provenance"]["layout"]["controls"]
        self.assertEqual(controls["wrong_os_rejected"], 128)
        self.assertIn("metadata gate", context["control_scope"]["wrong_os_rejected"])
        self.assertIn("identity check", context["control_scope"]["wrong_record_rejected"])
        self.assertIn("structural check", context["control_scope"]["wrong_record_geometry_rejected"])
        self.assertEqual(context["coverage"], dict(
            primary_records=mining["records"], descriptor_windows=mining["bounded_windows"],
            holdout_programs=holdout["records"], holdout_descriptor_windows=holdout["matched_windows"],
            exact_reference_windows=sources["factory_mining"]["anchors"]["exact_windows"],
        ))
        begin = context["layout"]["expanded_reference_descriptor_start_layer_relative"]
        width = context["layout"]["descriptor_bytes"]
        expected = {row["id"]: row["relative_offset"] - begin for row in self.atlas["fields"]
                    if begin <= row["relative_offset"]
                    and row["relative_offset"] + row.get("width_bytes", 1) <= begin + width}
        self.assertEqual(context["descriptor_relative_candidate_positions"], expected)
        self.assertTrue(set(expected).issubset({card["id"] for card in self.proof["cards"]}))
        self.assertTrue(set(context["inventory_context_ids"]).issubset({row["id"] for row in sources["inventory"]["entries"]}))
        self.assertEqual(sources["memory_correspondence"]["verified_filter_coarse_reads"], 0)

    def test_read_only_plan_has_ten_stop_gated_checks(self):
        checks = self.inventory["planned_read_only_verifications"]
        self.assertEqual(10, len(checks))
        self.assertTrue(all(not check["executed"] for check in checks))
        self.assertTrue(all(check["conditions"] and check["pass_criterion"] and check["stop_criterion"] for check in checks))

    def test_coverage_denominator_is_narrowly_scoped(self):
        coverage = self.inventory["coverage"]
        self.assertEqual(9, coverage["known_category_denominator"])
        self.assertIn("not sound-engine completeness", coverage["interpretation"])
        self.assertEqual(56, coverage["source_candidate_fields"])


if __name__ == "__main__":
    unittest.main()
