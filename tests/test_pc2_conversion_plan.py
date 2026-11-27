import copy
import unittest

from tools.pc1x_discovery.pc2_conversion_plan import SOURCE_SHA, TARGET_SHA, make_plan
from tools.validate_pc1x_parameter_patch import validate_patch


class ConversionPlanTests(unittest.TestCase):
    def setUp(self):
        self.source = {"sha256": SOURCE_SHA}
        self.target = {"sha256": TARGET_SHA, "os": "1.01"}
        self.registry = {"writable_count": 0, "parameters": [
            {"id": "synthetic_keymap", "category": "keymap", "access": {"can_stage_edit": False}}
        ]}

    def test_deterministic_read_only_and_inputs_immutable(self):
        before = copy.deepcopy((self.source, self.target, self.registry))
        plan = make_plan(self.source, self.target, self.registry, {})
        self.assertEqual(plan, make_plan(self.source, self.target, self.registry, {}))
        self.assertEqual(before, (self.source, self.target, self.registry))
        self.assertFalse(plan["can_apply"])
        self.assertFalse(plan["can_export_installable"])
        self.assertFalse(plan["can_transmit"])
        self.assertTrue(all(row["compatibility"] == "unknown" for row in plan["groups"]))
        self.assertFalse(validate_patch(plan, registry=self.registry)["can_apply"])
        self.assertEqual(validate_patch(plan, registry=self.registry)["status"], "invalid")

    def test_unsupported_resource_and_algorithm_remain_blocked(self):
        plan = make_plan(self.source, self.target, self.registry,
                         {"keymap": "unsupported", "algorithm": "unsupported"})
        rows = {r["group"]: r for r in plan["groups"]}
        self.assertEqual(rows["keymap"]["candidate_registry_ids"], ["synthetic_keymap"])
        self.assertEqual(rows["keymap"]["compatibility"], "unsupported")
        self.assertEqual(rows["algorithm"]["compatibility"], "unsupported")
        self.assertFalse(plan["can_apply"])

    def test_wrong_os_hash_and_unreviewed_write_capability_rejected(self):
        for target in ({"sha256": TARGET_SHA, "os": "2.02"}, {"sha256": "0" * 64, "os": "1.01"}):
            with self.assertRaises(ValueError):
                make_plan(self.source, target, self.registry, {})
        with self.assertRaises(ValueError):
            make_plan({"sha256": "0" * 64}, self.target, self.registry, {})
        with self.assertRaises(ValueError):
            make_plan(self.source, self.target, {"writable_count": 1, "parameters": []}, {})

    def test_structure_never_grants_permission_and_unknown_status_fails(self):
        plan = make_plan(self.source, self.target, self.registry, {"dsp": "structural_match"})
        self.assertFalse(plan["can_apply"])
        with self.assertRaises(ValueError):
            make_plan(self.source, self.target, self.registry, {"dsp": "verified_target"})


if __name__ == "__main__":
    unittest.main()
