import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from tools import inspect_liquid_t_benchmark as benchmark


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "coordination/results/PC1X-070"


def read_json(path):
    return json.loads(path.read_bytes())


def record(family, layers=(), flag=0):
    body = bytearray(240)
    body[:7] = b"Native\0"
    for label, bounds in layers:
        layer = bytearray(318)
        layer[:10] = bytes([33, 42, *bounds, 0, 100, flag, 6, 0, 3])
        layer[290:290 + len(label)] = label
        layer[-8:] = benchmark.TAIL_TAG
        body.extend(layer)
    body.extend(bytes(4))
    return struct.pack(">5I", family, 200, 0, len(body) + 20, 7) + body


def fixture():
    layers = ((b"piano seed", (1, 6)), (b"piano seed", (7, 12)), (b"saw seed", (1, 12)))
    contents = (record(15) + record(benchmark.PROGRAM_FAMILY, layers)
                + record(benchmark.PROGRAM_FAMILY, layers, flag=7) + bytes(4))
    header = bytearray(36)
    header[:4] = b"COOL"
    struct.pack_into(">I", header, 8, len(header) + len(contents))
    struct.pack_into(">i", header, 32, -len(contents))
    return bytes(header) + contents


class LiquidTBenchmarkTests(unittest.TestCase):
    def test_header_scan_predicts_every_marker_without_hardcoding_layer_count(self):
        summary = benchmark.audit_payload(fixture())
        self.assertEqual(summary["bounded_container_objects"], 3)
        self.assertEqual(summary["program_records"], 2)
        self.assertEqual(summary["layer_headers_by_variant"], [3, 3])
        self.assertEqual(summary["layer_stride_bytes"], 318)
        self.assertEqual(summary["predicted_layer_footers_matched"], 6)
        self.assertEqual(summary["distinct_source_labels_per_variant"], [2, 2])
        self.assertEqual(summary["source_label_families_per_variant"], {"piano_label": 2, "saw": 1})
        self.assertTrue(summary["adjacent_piano_label_header_pairs"])
        self.assertTrue(summary["same_source_label_order"])
        self.assertEqual(summary["control_companion_header_matches"], 0)
        self.assertEqual(summary["control_corrupted_signature_matches"], 0)

    def test_length_chain_and_record_scope_reject_corruption(self):
        original = fixture()
        mutations = ((8, b"\0" * 4), (32, b"\0" * 4), (48, b"\xff" * 4),
                     (52, b"\xff" * 4), (len(original) - 1, b"\x01"))
        for offset, value in mutations:
            damaged = original[:offset] + value + original[offset + len(value):]
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                benchmark.audit_payload(damaged)

    def test_footer_independently_rejects_a_header_prediction(self):
        image = fixture().replace(benchmark.TAIL_TAG, b"WrongTag", 1)
        with self.assertRaisesRegex(ValueError, "footer"):
            benchmark.audit_payload(image)

    def test_archive_and_members_are_checked_without_extraction_or_modification(self):
        payloads = {"LIQUIDT.PC3": fixture(), "LiquidT.pdf": b"synthetic PDF placeholder"}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive = root / "fixture.zip"
            with ZipFile(archive, "w") as container:
                for name, data in payloads.items():
                    container.writestr(name, data)
            original = archive.read_bytes()
            members = {key: (len(data), hashlib.sha256(data).hexdigest()) for key, data in payloads.items()}
            with patch.object(benchmark, "ARCHIVE_SHA256", hashlib.sha256(original).hexdigest()), \
                    patch.object(benchmark, "MEMBERS", members):
                self.assertEqual(benchmark.audit_archive(archive)["predicted_layer_footers_matched"], 6)
                members["LIQUIDT.PC3"] = len(payloads["LIQUIDT.PC3"]), "0" * 64
                with self.assertRaisesRegex(ValueError, "member SHA-256"):
                    benchmark.audit_archive(archive)
            self.assertEqual(archive.read_bytes(), original)
            self.assertEqual(list(root.iterdir()), [archive])
            with self.assertRaisesRegex(ValueError, "archive SHA-256"):
                benchmark.audit_archive(archive)

    def test_compatibility_evidence_uses_existing_read_only_ids_and_unknown_values(self):
        matrix = read_json(RESULTS / "compatibility.json")
        atlas = read_json(ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json")
        cards = read_json(ROOT / "evidence/pc1x-field-proof-cards-v0.1.json")
        allowlist = read_json(ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json")
        ids = {ident for row in matrix["rows"] for ident in row["catalog_ids"]}
        self.assertTrue(ids)
        self.assertTrue(ids <= {row["id"] for row in atlas["fields"]})
        self.assertTrue(ids <= {row["id"] for row in cards["cards"] if row["editable"] is False})
        self.assertTrue(ids <= {row["id"] for row in allowlist["fields"]
                                if row["edit_allowed_in_android_general"] is False})
        self.assertEqual(matrix["source_model"], "Kurzweil PC3")
        self.assertEqual(matrix["target_model"], "Kurzweil PC1X")
        self.assertFalse(matrix["write_allowed"])
        self.assertFalse(matrix["model_transfer_verified"])
        for row in matrix["rows"]:
            self.assertIsNone(row["verified_pc1x_value"])
            self.assertIsNone(row["pc1x_algorithm"])
            self.assertTrue(set(row["pc1x_os_context"]) <= {"1.01", "2.02"})
            self.assertTrue(row["blocker"])

    def test_recipe_respects_layer_budget_and_fails_the_actual_patch_validator(self):
        draft = read_json(RESULTS / "recipe-draft.json")
        matrix = read_json(RESULTS / "compatibility.json")
        ids = {ident for row in matrix["rows"] for ident in row["catalog_ids"]}
        self.assertEqual(draft["layer_budget"], 4)
        self.assertLessEqual(len(draft["layers"]), draft["layer_budget"])
        self.assertEqual(sum(not layer["optional"] for layer in draft["layers"]), 1)
        self.assertEqual(draft["status"], "blocked")
        self.assertFalse(draft["changes"])
        for control in ("can_stage_edit", "can_export", "can_transmit"):
            self.assertIs(draft[control], False)
        for intent in draft["parameter_intents"]:
            self.assertIn(intent["parameter_id"], ids)
            self.assertIsNone(intent["layer_index"])
            self.assertIsNone(intent["proposed_value"])
            self.assertIsNone(intent["expected_current_value"])
            self.assertEqual(intent["status"], "blocked")
        rejected = subprocess.run(
            [sys.executable, str(ROOT / "tools/validate_pc1x_parameter_patch.py"), str(RESULTS / "recipe-draft.json")],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        result = json.loads(rejected.stdout)
        self.assertFalse(result["can_apply"])
        self.assertIn("non_dry_run", {issue["code"] for issue in result["issues"]})


if __name__ == "__main__":
    unittest.main()
