import copy
import unittest

from jsonschema import ValidationError

from validate_semantic_dependencies import HERE, load_json, validate


class SemanticDependenciesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = load_json(HERE / "semantic-dependencies.schema.json")
        cls.original = load_json(HERE / "semantic-dependencies.synthetic.json")

    def setUp(self):
        self.graph = copy.deepcopy(self.original)

    def test_original_graph_and_order_independence(self):
        report = validate(self.graph, self.schema)
        self.assertEqual(report["node_count"], 7)
        self.assertEqual(report["scenario_count"], 3)
        self.assertEqual(report["writable_count"], 0)
        self.assertTrue(all(p["visible"] and not p["editable"] for p in report["parameters"].values()))
        self.graph["nodes"].reverse()
        self.assertEqual(report, validate(self.graph, self.schema))

    def test_typed_synthetic_domain_does_not_allow_edit(self):
        node = self.graph["nodes"][0]
        node.update(value_type="integer", allowed_values=[11, 12])
        node["editable_when"]["state"] = "unknown"
        result = validate(self.graph, self.schema)["parameters"][node["parameter_id"]]
        self.assertEqual(result["editability"], "unknown")
        self.assertFalse(result["editable"])
        for invalid in (True, 11.0, "11", None):
            with self.subTest(invalid=invalid):
                node["allowed_values"] = [invalid]
                with self.assertRaises((ValueError, ValidationError)):
                    validate(self.graph, self.schema)

    def test_rejects_invalid_graphs(self):
        mutations = {
            "cycle": lambda g: g["nodes"][0]["requires"].append(g["nodes"][1]["parameter_id"]),
            "self_cycle": lambda g: g["nodes"][0]["requires"].append(g["nodes"][0]["parameter_id"]),
            "missing_ref": lambda g: g["nodes"][0]["requires"].append("synthetic.missing"),
            "undeclared_condition_ref": lambda g: g["nodes"][1]["visible_when"]["refs"].append("synthetic.missing"),
            "duplicate_id": lambda g: g["nodes"][1].update(parameter_id=g["nodes"][0]["parameter_id"]),
            "os_mismatch": lambda g: g["target"].update(os="2.02"),
            "false_identity": lambda g: g["target"].update(identity_verified=True),
            "automatic_promotion": lambda g: g["policy"].update(automatic_promotion=True),
            "editable_true": lambda g: g["nodes"][1]["editable_when"].update(state="true"),
            "invented_domain": lambda g: g["nodes"][0].update(allowed_values=[1]),
            "invented_proof": lambda g: g["nodes"][0].update(evidence_refs=["EDITOR_PC2"]),
            "unknown_dependency_marked_true": lambda g: g["nodes"][1]["visible_when"].update(state="true"),
            "missing_impact": lambda g: g["scenarios"][0]["affected"].pop(),
            "extra_impact": lambda g: g["scenarios"][0]["affected"].append(g["nodes"][0]["parameter_id"]),
            "unknown_scenario_root": lambda g: g["scenarios"][0].update(changed="synthetic.missing"),
            "duplicate_scenario": lambda g: g["scenarios"][1].update(id=g["scenarios"][0]["id"]),
        }
        for name, mutate in mutations.items():
            with self.subTest(name=name):
                graph = copy.deepcopy(self.original)
                mutate(graph)
                with self.assertRaises((ValidationError, ValueError)):
                    validate(graph, self.schema)


if __name__ == "__main__":
    unittest.main(verbosity=2)
