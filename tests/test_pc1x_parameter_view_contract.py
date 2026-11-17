"""Coordinator-only structural checks for the read-only UI view contract."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/pc1x-parameter-view-v0.1.schema.json"

class ParameterViewContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))

    def test_required_sections(self):
        self.assertEqual(set(self.schema["required"]), set(self.schema["properties"]))
        self.assertFalse(self.schema["additionalProperties"])

    def test_candidate_cannot_become_editable(self):
        capability = self.schema["properties"]["capability"]
        self.assertEqual(capability["properties"]["offline_editable"]["const"], False)
        self.assertEqual(capability["properties"]["device_writable"]["const"], False)
        self.assertIn("block_reason", capability["required"])
        self.assertEqual(capability["properties"]["block_reason"]["minLength"], 1)

    def test_unverified_device_and_missing_proof_are_mandatory(self):
        evidence = self.schema["properties"]["evidence"]
        self.assertEqual(evidence["properties"]["pc1x_verified"]["const"], False)
        self.assertGreaterEqual(evidence["properties"]["missing_proof"]["minItems"], 1)
        self.assertIn("missing_proof", evidence["required"])

    def test_unknowns_are_explicit(self):
        scope = self.schema["properties"]["scope"]["properties"]
        self.assertIn("null", scope["algorithm"]["type"])
        self.assertIn("null", scope["layer"]["type"])
        self.assertIn("unknown", self.schema["properties"]["dependencies"]["properties"]["completeness"]["enum"])

    def test_missing_catalog_not_unsupported(self):
        states = self.schema["properties"]["taxonomy"]["properties"]["catalog_status"]["enum"]
        self.assertIn("not_catalogued", states)
        self.assertNotIn("unsupported_by_device", states)

    def test_synthetic_view_fixtures_against_schema(self):
        """Validate representative instances without external jsonschema dependency."""
        import copy
        schema = self.schema
        base = {
            "schema_version": "pc1x-parameter-view/0.1",
            "parameter_id": "synthetic-only",
            "scope": {"program": None, "layer": None, "algorithm": None, "os": "unknown"},
            "taxonomy": {"family": "unknown", "catalog_status": "candidate"},
            "display": {"label": "Synthetic field", "value": None, "unit": None, "domain": None},
            "evidence": {"source_kind": "SYNTHETIC", "pc1x_verified": False, "missing_proof": ["device semantics"]},
            "capability": {"readable": "unknown", "offline_editable": False, "device_writable": False, "block_reason": "No PC1X proof"},
            "dependencies": {"known": [], "completeness": "unknown"}
        }
        def validate(node, spec):
            if "const" in spec and node != spec["const"]:
                return False
            if "enum" in spec and node not in spec["enum"]:
                return False
            types = spec.get("type", [])
            if isinstance(types, str):
                types = [types]
            checks = {
                "object": lambda x: isinstance(x, dict),
                "array": lambda x: isinstance(x, list),
                "string": lambda x: isinstance(x, str),
                "integer": lambda x: type(x) is int,
                "number": lambda x: type(x) in (int, float),
                "boolean": lambda x: type(x) is bool,
                "null": lambda x: x is None
            }
            if types and not any(checks[t](node) for t in types):
                return False
            if isinstance(node, dict):
                if any(k not in node for k in spec.get("required", [])):
                    return False
                props = spec.get("properties", {})
                if spec.get("additionalProperties") is False and any(k not in props for k in node):
                    return False
                return all(validate(v, props[k]) for k, v in node.items() if k in props)
            if isinstance(node, list):
                if spec.get("uniqueItems") and len(set(map(repr, node))) != len(node):
                    return False
                return all(validate(x, spec.get("items", {})) for x in node)
            if isinstance(node, str) and len(node) < spec.get("minLength", 0):
                return False
            if type(node) is int and ("minimum" in spec and node < spec["minimum"] or "maximum" in spec and node > spec["maximum"]):
                return False
            return True
        self.assertTrue(validate(base, schema))
        missing = copy.deepcopy(base); del missing["capability"]["block_reason"]
        writable = copy.deepcopy(base); writable["capability"]["device_writable"] = True
        editable = copy.deepcopy(base); editable["capability"]["offline_editable"] = True
        os_missing = copy.deepcopy(base); os_missing["scope"]["os"] = ""
        bad_layer = copy.deepcopy(base); bad_layer["scope"]["layer"] = 5
        bad_proof = copy.deepcopy(base); bad_proof["evidence"]["missing_proof"] = [""]
        extra = copy.deepcopy(base); extra["secret_transport"] = "unsafe"
        for bad in (missing, writable, editable, os_missing, bad_layer, bad_proof, extra):
            self.assertFalse(validate(bad, schema))
        uncatalogued = copy.deepcopy(base)
        uncatalogued["taxonomy"]["family"] = "FX"
        uncatalogued["taxonomy"]["catalog_status"] = "not_catalogued"
        self.assertTrue(validate(uncatalogued, schema))

if __name__ == "__main__":
    unittest.main()
