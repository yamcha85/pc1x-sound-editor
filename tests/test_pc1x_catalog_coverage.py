"""Coordinator-only static guard for PC1X candidate coverage (no device access)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json"
PROMOTION = ROOT / "evidence/pc1x-editability-promotion-matrix-v1.json"


class CatalogCoverageGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = json.loads(SOURCE.read_text(encoding="utf-8"))
        cls.promotion = json.loads(PROMOTION.read_text(encoding="utf-8"))

    def test_unique_aligned_candidate_ids(self):
        a, b = self.source["fields"], self.promotion["fields"]
        self.assertEqual(len(a), 56, "Unexpected candidate loss/addition requires explicit audit")
        self.assertEqual(len(a), self.source["candidate_count"])
        self.assertEqual(len(b), self.promotion["candidate_count"])
        ids = [x["id"] for x in a]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ids, [x["id"] for x in b])
        self.assertEqual([x["ordinal"] for x in a], [x["ordinal"] for x in b])
        self.assertEqual([x["ordinal"] for x in a], list(range(1, 57)))

    def test_no_unproven_edit_promotion(self):
        self.assertEqual(self.source["general_android_write_allowlist"], [])
        self.assertEqual(self.promotion["approved_for_general_edit"], 0)
        for source, promoted in zip(self.source["fields"], self.promotion["fields"]):
            with self.subTest(field=source["id"]):
                self.assertTrue(source["missing_proof"])
                self.assertTrue(promoted["missing_proof"])
                self.assertFalse(source["edit_allowed_in_android_general"])
                self.assertFalse(promoted["android_edit_allowed"])
                self.assertFalse(promoted["pc1x_write_allowed"])
                self.assertEqual(promoted["current_state"], "candidate_read_only")

    def test_every_gate_requires_independent_evidence(self):
        required = set(self.promotion["gate_definitions"])
        self.assertEqual(len(required), 10)
        for field in self.promotion["fields"]:
            with self.subTest(field=field["id"]):
                self.assertEqual(set(field["gates"]), required)
                self.assertTrue(all(
                    value == "not_independently_proven"
                    for value in field["gates"].values()
                ))

    def test_candidate_scope_cannot_become_implicit_pc1x_capability(self):
        """PC2 samples and layer projections are not verified PC1X write domains."""
        for field in self.source["fields"]:
            with self.subTest(field=field["id"]):
                self.assertEqual(field["context"]["pc1x_projection"]["model"], "Kurzweil PC1X")
                self.assertEqual(field["context"]["pc1x_projection"]["os_202"], "untested")
                self.assertTrue(field["valid_write_range"].startswith("NOT ESTABLISHED:"))
                projections = field["projected_offsets"]
                self.assertEqual([p["layer"] for p in projections], [1, 2, 3, 4])
                self.assertEqual(len(projections), 4)

    def test_candidate_fields_have_no_duplicate_or_blank_scope(self):
        """Prevent malformed candidate records from silently reaching Android UI."""
        source_fields = self.source["fields"]
        promoted_fields = self.promotion["fields"]
        self.assertEqual(len(source_fields), len(promoted_fields))
        for source, promoted in zip(source_fields, promoted_fields):
            with self.subTest(field=source["id"]):
                self.assertIsInstance(source["id"], str)
                self.assertTrue(source["id"].strip())
                self.assertEqual(source["id"], promoted["id"])
                self.assertTrue(str(source["field_role"]).strip())
                self.assertTrue(str(source["ambiguity"]).strip())
                self.assertTrue(all(isinstance(p, dict) and p for p in source["projected_offsets"]))
                self.assertEqual(len({p["layer"] for p in source["projected_offsets"]}), 4)
                self.assertFalse(source["edit_allowed_in_android_general"])
                self.assertFalse(promoted["android_edit_allowed"])
                self.assertFalse(promoted["pc1x_write_allowed"])

    def test_provenance_and_context_not_missing(self):
        for field in self.source["fields"]:
            with self.subTest(field=field["id"]):
                self.assertTrue(field["field_role"])
                self.assertTrue(field["context"])
                self.assertIn("pc1x_projection", field["context"])
                self.assertIn("pc2_gui", field["context"])
                self.assertTrue(field["evidence_declared_in_atlas"])
                self.assertTrue(field["ambiguity"])


if __name__ == "__main__":
    unittest.main()
