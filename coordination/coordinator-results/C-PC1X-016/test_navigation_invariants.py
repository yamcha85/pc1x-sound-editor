#!/usr/bin/env python3
"""C-PC1X-016: offline navigation-contract invariants; no device I/O."""
import copy
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
ATLAS = ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json"
NAV = ROOT / "coordination/coordinator-results/C-PC1X-015/navigation-contract.json"


def validate(atlas, nav):
    fields = atlas["fields"]
    ids = [field["id"] for field in fields]
    if not ids or any(not isinstance(i, str) or not i for i in ids):
        raise ValueError("missing/invalid parameter ID")
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate parameter ID")
    if len(ids) != nav["candidate_count"]:
        raise ValueError("candidate count mismatch")
    if nav["editable_count"] != 0:
        raise ValueError("unverified editable fields")
    if "unclassified" not in nav["root"]:
        raise ValueError("missing primary navigation fallback")
    unc = nav["uncategorized"]
    if unc["id"] != "unclassified" or unc["status"] != "candidate":
        raise ValueError("invalid fallback classification")
    if unc["offline_editable"] is not False or unc["device_writable"] is not False:
        raise ValueError("unsafe fallback capability")
    if "all 56 candidates" not in unc["includes"]:
        raise ValueError("fallback coverage not declared")
    if nav["family_default_state"] != "not_catalogued":
        raise ValueError("absent family incorrectly marked unsupported")
    rules = " ".join(nav["rules"]).lower()
    if "exactly once" not in rules or "not treat absence" not in rules:
        raise ValueError("navigation coverage policy missing")


class NavigationInvariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
        cls.nav = json.loads(NAV.read_text(encoding="utf-8"))

    def test_current_contract(self):
        validate(self.atlas, self.nav)

    def test_count_mismatch_rejected(self):
        altered = copy.deepcopy(self.nav)
        altered["candidate_count"] += 1
        with self.assertRaises(ValueError):
            validate(self.atlas, altered)

    def test_duplicate_id_rejected(self):
        altered = copy.deepcopy(self.atlas)
        altered["fields"][1]["id"] = altered["fields"][0]["id"]
        with self.assertRaises(ValueError):
            validate(altered, self.nav)

    def test_missing_fallback_rejected(self):
        altered = copy.deepcopy(self.nav)
        altered["root"].remove("unclassified")
        with self.assertRaises(ValueError):
            validate(self.atlas, altered)

    def test_write_enabled_rejected(self):
        altered = copy.deepcopy(self.nav)
        altered["uncategorized"]["device_writable"] = True
        with self.assertRaises(ValueError):
            validate(self.atlas, altered)

    def test_unsupported_inference_rejected(self):
        altered = copy.deepcopy(self.nav)
        altered["family_default_state"] = "unsupported"
        with self.assertRaises(ValueError):
            validate(self.atlas, altered)


if __name__ == "__main__":
    unittest.main()
