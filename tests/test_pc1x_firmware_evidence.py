import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from jsonschema import Draft202012Validator

from tools.pc1x_discovery.firmware import cpu32_links, evaluate, marker_offsets, sha, summarize


class FirmwareEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.inventory = dict(version="synthetic/1", sha256=sha(bytes(64)), verified_code=[[8, 32]], bytes=64)
        self.trace = dict(id="trace-a", parameter="toy.filter", version="synthetic/1",
                          image_sha256=self.inventory["sha256"], scope="layer", layout="toy",
                          context="algorithm-one", offset=2,
                          sites=dict(entry=8, load=12, transform=16, sink=20),
                          operations=[dict(op="sign8", operand=0), dict(op="multiply", operand=2)],
                          alternative="unsigned implementation")
        self.observations = [self.row(255, -2, "session-a"), self.row(2, 4, "session-b")]

    def row(self, encoded, display, group):
        return dict(parameter="toy.filter", version="synthetic/1", scope="layer", layout="toy",
                    context="algorithm-one", group=group, fingerprint=sha(group.encode() + bytes([encoded])),
                    encoded=encoded, display=display, source="SYNTHETIC_INDEPENDENT")

    def report(self, traces=None):
        return evaluate(self.inventory, [self.trace] if traces is None else traces, self.observations)

    def test_unmapped_opcode_is_not_a_link_and_marker_order_matters(self):
        image = b"\x4e\xb9\x00\x08\x00\x00" + bytes(10)
        self.assertEqual(cpu32_links(image, 0), dict(opcode_words=1, aligned_in_image=0, prologue_shaped=0))
        anchored = b"\x4e\xb9\x00\x00\x00\x08\x00\x00\x4e\x56"
        self.assertEqual(cpu32_links(anchored, 0)["prologue_shaped"], 1)
        marker_data = b"P" + bytes(15) + b"Q" + bytes(15) + b"R"
        self.assertEqual(marker_offsets(marker_data, (80, 81, 82)), {0})
        self.assertEqual(marker_offsets(marker_data, (82, 81, 80)), set())

    def test_unanchored_data_span_is_excluded(self):
        self.trace["sites"]["load"] = 36
        case = self.report()["evidence"][0]
        self.assertEqual(case["confidence"], "unanchored")
        self.assertEqual(case["site_evidence"], "unverified_sites")
        self.assertEqual(case["scores"]["support"], 2)
        self.assertEqual(case["observational_fit"], "matched_observations")

    def test_wrong_version_layout_or_cross_device_evidence_is_excluded(self):
        self.observations[0]["version"] = "synthetic/2"
        self.observations[1]["layout"] = "other"
        self.observations.append(dict(self.row(128, -256, "editor"), source="PC2_GUI"))
        case = self.report()["evidence"][0]
        self.assertEqual(case["scores"]["incompatible"], 3)
        self.assertEqual(case["observational_fit"], "insufficient_observations")
        self.trace["image_sha256"] = "0" * 64
        self.assertEqual(self.report()["evidence"][0]["confidence"], "incompatible_image")

    def test_unsigned_model_is_contradicted_by_negative_holdout(self):
        self.trace["operations"].pop(0)
        case = self.report()["evidence"][0]
        self.assertEqual(case["observational_fit"], "contradicted")
        self.assertEqual(case["scores"]["contradictions"], 1)
        self.assertEqual(case["scores"]["support"], 1)

    def test_competing_anchored_paths_remain_ambiguous(self):
        second = copy.deepcopy(self.trace)
        second.update(id="trace-b", offset=7)
        report = self.report([second, self.trace])
        self.assertEqual([r["trace"]["id"] for r in report["evidence"]], ["trace-a", "trace-b"])
        self.assertTrue(all(r["observational_fit"] == "ambiguous" and not r["static_provenance_verified"]
                            for r in report["evidence"]))

    def test_duplicate_capture_cannot_supply_independent_support(self):
        self.observations[1]["group"] = self.observations[0]["group"]
        self.observations.append(dict(self.observations[0], group="copied capture"))
        case = self.report()["evidence"][0]
        self.assertEqual(case["scores"]["duplicates"], 1)
        self.assertEqual(case["observational_fit"], "insufficient_observations")

    def test_matching_observations_and_code_spans_cannot_verify_a_value_path(self):
        self.inventory["version"] = self.trace["version"] = "2.02"
        for row in self.observations:
            row.update(version="2.02", source="PC1X_INDEPENDENT")
        case = self.report()["evidence"][0]
        self.assertEqual(case["confidence"], "unanchored")
        self.assertEqual(case["site_evidence"], "sites_in_verified_spans")
        self.assertEqual(case["observational_fit"], "matched_observations")
        self.assertFalse(case["static_provenance_verified"])

    def test_private_and_public_schema_and_no_evidence_leak(self):
        report = self.report()
        schema = json.loads(Path("schemas/pc1x-firmware-evidence.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(report)
        public = summarize(report)
        validator.validate(public)
        self.assertEqual(public["counts"]["supported"], 0)
        self.assertEqual(public["verified_firmware_paths"], 0)
        self.assertEqual(public["observational_fit_counts"]["matched_observations"], 1)
        self.assertNotIn("toy", json.dumps(public))
        self.assertNotIn(self.inventory["sha256"], json.dumps(public))

    def test_cli_checks_image_and_emits_only_summary_when_requested(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, image, output = (root / n for n in ("input.json", "toy.bin", "summary.json"))
            source.write_text(json.dumps(dict(inventory=self.inventory, traces=[self.trace],
                                              observations=self.observations)))
            args = [sys.executable, "-m", "tools.pc1x_discovery.firmware", "validate",
                    str(source), str(image), str(output), "--public-summary"]
            image.write_bytes(bytes([1]) * 64)
            failed = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(failed.returncode, 2)
            self.assertIn("image hash or size mismatch", failed.stderr)
            self.assertFalse(output.exists())
            image.write_bytes(bytes(64))
            subprocess.run(args, check=True, capture_output=True)
            self.assertEqual(json.loads(output.read_text()), summarize(self.report()))

    def test_cli_rejects_overwrites_and_private_reports_in_checkouts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, image, existing = (root / n for n in ("input.json", "toy.bin", "summary.json"))
            source.write_text(json.dumps(dict(inventory=self.inventory, traces=[self.trace],
                                              observations=self.observations)))
            image.write_bytes(bytes(64))
            existing.write_text("keep")
            command = [sys.executable, "-m", "tools.pc1x_discovery.firmware", "validate", str(source), str(image)]
            for target, expected in ((source, "differ from input"), (image, "differ from input"),
                                     (existing, "new file")):
                with self.subTest(target=target.name):
                    before = target.read_bytes()
                    outcome = subprocess.run(command + [str(target), "--public-summary"], capture_output=True, text=True)
                    self.assertEqual(outcome.returncode, 2)
                    self.assertIn(expected, outcome.stderr)
                    self.assertEqual(target.read_bytes(), before)
            (root / ".git").write_text("gitdir: a-worktree")
            output = root / "private.json"
            outcome = subprocess.run(command + [str(output)], capture_output=True, text=True)
            self.assertEqual(outcome.returncode, 2)
            self.assertIn("local_only", outcome.stderr)
            self.assertFalse(output.exists())
