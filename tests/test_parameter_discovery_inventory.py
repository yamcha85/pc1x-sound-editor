import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_parameter_gap_inventory


class ParameterDiscoveryInventoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build_parameter_gap_inventory.build()
        cls.inventory = json.loads(
            (ROOT / "coordination/results/PC1X-047/parameter-gap-inventory.json").read_text(encoding="utf-8")
        )
        cls.atlas = json.loads((ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json").read_text(encoding="utf-8"))
        cls.proof = json.loads((ROOT / "evidence/pc1x-field-proof-cards-v0.1.json").read_text(encoding="utf-8"))
        cls.allow = json.loads((ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json").read_text(encoding="utf-8"))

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
