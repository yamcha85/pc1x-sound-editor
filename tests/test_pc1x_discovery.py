import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from jsonschema import Draft202012Validator

from tools.pc1x_discovery.engine import analyze, strict_load


class DiscoveryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.before = bytearray(1218)
        self.after = bytearray(self.before)
        self.after[474] = 0x20
        self.write("a.body", self.before)
        self.write("b.body", self.after)
        self.manifest = {"schema_version": "pc1x-discovery-experiments/1", "experiments": [self.experiment()]}

    def write(self, name, data):
        (self.root / name).write_bytes(data)

    def spec(self, name, data):
        return {"path": name, "sha256": hashlib.sha256(data).hexdigest(), "codec": "decoded_body",
                "bytes": len(data), "body_bytes": len(data), "program": "synthetic", "slot": "test-slot",
                "os": "test-os", "layer": 0, "algorithm": "test-algorithm", "timestamp": None}

    def experiment(self):
        return {"id": "one", "source": "SYNTHETIC", "action": "single synthetic change",
                "layout": "pc1x_observed_290_232", "confounders": [],
                "before": self.spec("a.body", self.before), "after": self.spec("b.body", self.after)}

    def test_single_bit_and_layer_projection(self):
        report = analyze(self.manifest, self.root)
        schema = json.loads(Path("schemas/pc1x-discovery-report.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(report)
        row = report["experiments"][0]["changes"][0]
        self.assertEqual((row["offset"], row["layer_relative_offset"], row["xor_mask"]), (474, 184, "20"))
        self.assertEqual(row["layer_index"], 0)
        self.assertFalse(report["experiments"][0]["writable"])
        self.assertEqual([], report["experiments"][0]["confounders"])

    def test_four_layers_and_contiguous_multibyte(self):
        for offset in (290 + 232, 290 + 2 * 232, 290 + 3 * 232, 291 + 3 * 232):
            self.after[offset] = 1
        self.write("b.body", self.after)
        self.manifest["experiments"][0]["after"] = self.spec("b.body", self.after)
        result = analyze(self.manifest, self.root)["experiments"][0]
        self.assertEqual({c["layer_index"] for c in result["changes"]}, {0, 1, 2, 3})
        self.assertIn({"start": 986, "end": 987}, result["intervals"])
        self.assertEqual(result["synthetic_multibyte_hypotheses"], [])
        self.assertIn("cross_layer_change", result["confounders"])

    def test_unproved_layout_and_determinism(self):
        self.manifest["experiments"][0]["layout"] = "UNKNOWN"
        report = analyze(self.manifest, self.root)
        self.assertEqual(report, analyze(self.manifest, self.root))
        self.assertEqual(report["experiments"][0]["changes"][0]["region"], "unclassified")
        self.assertEqual(report["hypotheses"][0]["confidence"], "unverified_correlation")

    def test_hash_size_context_and_multi_offset_confounder(self):
        self.write("b.body", bytes(1218))
        with self.assertRaises(ValueError):
            analyze(self.manifest, self.root)
        self.write("b.body", self.after)
        other = copy.deepcopy(self.manifest)
        other["experiments"][0]["after"]["os"] = "2.02"
        other["experiments"][0]["confounders"] = ["multiple GUI changes"]
        result = analyze(other, self.root)["experiments"][0]
        self.assertIn("os_changed", result["confounders"])
        self.assertIn("multiple GUI changes", result["confounders"])
        other["experiments"][0]["after"]["body_bytes"] = 986
        with self.assertRaises(ValueError):
            analyze(other, self.root)

    def test_rollback_and_counterexample(self):
        first = self.manifest["experiments"][0]
        second = copy.deepcopy(first)
        second["id"] = "rollback"
        second["before"], second["after"] = second["after"], second["before"]
        third = copy.deepcopy(first)
        third["id"] = "no_change"
        third["after"] = copy.deepcopy(third["before"])
        self.manifest["experiments"] = [first, second, third]
        hypothesis = analyze(self.manifest, self.root)["hypotheses"][0]
        self.assertEqual(hypothesis["support"], ["one", "rollback"])
        self.assertEqual(hypothesis["counterexamples"], ["no_change"])

    def test_private_report_omits_original_values_and_paths(self):
        self.manifest["experiments"][0]["source"] = "PC1X_READBACK"
        encoded = json.dumps(analyze(self.manifest, self.root))
        self.assertNotIn("a.body", encoded)
        self.assertNotIn('"before":', encoded)
        self.assertNotIn('"after":', encoded)

    def test_duplicate_json_and_unknown_fields(self):
        path = self.root / "bad.json"
        path.write_text('{"x":1,"x":2}', encoding="utf-8")
        with self.assertRaises(ValueError):
            strict_load(path)
        self.manifest["extra"] = True
        with self.assertRaises(ValueError):
            analyze(self.manifest, self.root)

    def test_observed_frame_and_corrupt_checksum(self):
        vectors = Path("android/app/src/test/resources/research-codec-vectors.tsv").read_text(encoding="utf-8")
        line = next(line for line in vectors.splitlines() if line.startswith("frame1\t"))
        frame = bytes.fromhex(line.split("\t")[-1])
        self.write("frame.syx", frame)
        spec = self.spec("frame.syx", frame)
        spec.update(codec="pc1x_observed_form1", body_bytes=522, program="Synthetic")
        experiment = self.manifest["experiments"][0]
        experiment["before"] = spec
        experiment["after"] = copy.deepcopy(spec)
        result = analyze(self.manifest, self.root)
        self.assertEqual(result["experiments"][0]["changes"], [])
        corrupt = bytearray(frame)
        corrupt[-2] ^= 1
        self.write("bad.syx", corrupt)
        bad = self.spec("bad.syx", corrupt)
        bad.update(codec="pc1x_observed_form1", body_bytes=522, program="Synthetic")
        experiment["after"] = bad
        with self.assertRaises(ValueError):
            analyze(self.manifest, self.root)

    def test_different_name_lengths_decode_without_fixed_header_assumption(self):
        vectors = Path("android/app/src/test/resources/research-codec-vectors.tsv").read_text(encoding="utf-8")
        frame = bytes.fromhex(next(line for line in vectors.splitlines() if line.startswith("frame1\t")).split("\t")[-1])
        end = frame.index(0, 13)
        renamed = frame[:13] + b"Long Synthetic Name" + frame[end:]
        self.write("short.syx", frame)
        self.write("long.syx", renamed)
        first = self.spec("short.syx", frame)
        second = self.spec("long.syx", renamed)
        first.update(codec="pc1x_observed_form1", body_bytes=522, program="Synthetic")
        second.update(codec="pc1x_observed_form1", body_bytes=522, program="Long Synthetic Name")
        experiment = self.manifest["experiments"][0]
        experiment["before"], experiment["after"] = first, second
        result = analyze(self.manifest, self.root)["experiments"][0]
        self.assertEqual(result["changes"], [])
        self.assertIn("program_changed", result["confounders"])

    def test_baseline_context_change_is_flagged(self):
        experiment = self.manifest["experiments"][0]
        experiment["after"]["program"] = "another program"
        experiment["after"]["algorithm"] = "other"
        flags = analyze(self.manifest, self.root)["experiments"][0]["confounders"]
        self.assertIn("program_changed", flags)
        self.assertIn("algorithm_changed", flags)

    def test_groups_include_each_action_and_context(self):
        first = self.manifest["experiments"][0]
        second = copy.deepcopy(first)
        second.update(id="second", action="different action")
        third = copy.deepcopy(first)
        third["id"] = "third"
        third["before"]["algorithm"] = third["after"]["algorithm"] = "different algorithm"
        self.manifest["experiments"] = [first, second, third]
        result = analyze(self.manifest, self.root)
        self.assertEqual(len(result["hypotheses"]), 3)
        self.assertEqual({tuple(h["support"]) for h in result["hypotheses"]}, {("one",), ("second",), ("third",)})
        schema = json.loads(Path("schemas/pc1x-discovery-report.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator(schema).validate(result)

    def test_different_body_sizes_do_not_produce_counterexamples(self):
        body = bytes(522)
        self.write("single.body", body)
        other = self.experiment()
        other.update(id="smaller", before=self.spec("single.body", body), after=self.spec("single.body", body))
        self.manifest["experiments"].append(other)
        hypothesis = analyze(self.manifest, self.root)["hypotheses"][0]
        self.assertEqual(hypothesis["body_bytes"], 1218)
        self.assertEqual(hypothesis["support"], ["one"])
        self.assertEqual(hypothesis["counterexamples"], [])
        self.assertEqual(hypothesis["non_comparable"], ["smaller"])

    def test_pc2_body_with_unknown_layer_geometry_supports_absolute_offset(self):
        before, after = bytes(1096), self.after[:1096]
        self.write("pc2_a.body", before)
        self.write("pc2_b.body", after)
        experiment = self.manifest["experiments"][0]
        experiment.update(source="PC2_GUI", layout="UNKNOWN", before=self.spec("pc2_a.body", before),
                          after=self.spec("pc2_b.body", after))
        report = analyze(self.manifest, self.root)
        change = report["experiments"][0]["changes"][0]
        hypothesis = report["hypotheses"][0]
        self.assertEqual(change["offset"], 474)
        self.assertIsNone(change["layer_relative_offset"])
        self.assertIsNone(hypothesis["candidate_id"])
        self.assertEqual(hypothesis["support"], ["one"])

    def test_pc2_cannot_claim_pc1x_relative_geometry(self):
        self.manifest["experiments"][0]["source"] = "PC2_GUI"
        with self.assertRaisesRegex(ValueError, "PC2 GUI evidence requires absolute offsets"):
            analyze(self.manifest, self.root)

    def test_cli_never_overwrites_an_existing_file_or_capture_alias(self):
        manifest_path = self.root / "experiment.json"
        manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")
        output = self.root / "report.json"
        command = [sys.executable, "-m", "tools.pc1x_discovery", str(manifest_path)]
        created = subprocess.run([*command, str(output)], capture_output=True, text=True)
        self.assertEqual(created.returncode, 0, created.stderr)
        contents = output.read_bytes()
        repeated = subprocess.run([*command, str(output)], capture_output=True, text=True)
        self.assertNotEqual(repeated.returncode, 0)
        self.assertEqual(output.read_bytes(), contents)

        alias = self.root / "alias.json"
        os.link(self.root / "a.body", alias)
        rejected = subprocess.run([*command, str(alias)], capture_output=True, text=True)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn("output must be a new file", rejected.stderr)
        self.assertEqual((self.root / "a.body").read_bytes(), self.before)

    def test_proposals_distinguish_counterexamples_from_replication(self):
        first = self.manifest["experiments"][0]
        repeated = analyze(self.manifest, self.root)["next_experiments"]
        self.assertIn("second independent pair", repeated[0]["proposal"])
        unchanged = copy.deepcopy(first)
        unchanged.update(id="unchanged", after=copy.deepcopy(first["before"]))
        self.manifest["experiments"].append(unchanged)
        counter = analyze(self.manifest, self.root)["next_experiments"]
        self.assertIn("opposing pairs", counter[0]["proposal"])
        self.assertNotEqual(repeated, counter)

    def test_confounded_and_unknown_are_not_support_or_counterexamples(self):
        first = self.manifest["experiments"][0]
        second = copy.deepcopy(first)
        second.update(id="confounded", confounders=["multiple changes"])
        third = copy.deepcopy(first)
        third.update(id="confounded-no-change", confounders=["unknown operation"])
        third["after"] = copy.deepcopy(third["before"])
        self.manifest["experiments"] = [first, second, third]
        h = analyze(self.manifest, self.root)["hypotheses"][0]
        self.assertEqual(h["support"], ["one"])
        self.assertEqual(h["counterexamples"], [])
        self.assertEqual(h["uncertain"], ["confounded", "confounded-no-change"])
        first["before"]["os"] = first["after"]["os"] = "UNKNOWN"
        unknown = next(h for h in analyze(self.manifest, self.root)["hypotheses"] if h["context"]["os"] == "UNKNOWN")
        self.assertEqual(unknown["support"], [])
        self.assertEqual(unknown["uncertain"], ["one"])

    def test_declared_layer_must_exist(self):
        body = bytes(522)
        self.write("single.body", body)
        spec = self.spec("single.body", body)
        spec["layer"] = 1
        self.manifest["experiments"][0].update(before=spec, after=copy.deepcopy(spec))
        with self.assertRaisesRegex(ValueError, "layer outside"):
            analyze(self.manifest, self.root)

    def test_synthetic_claim_never_exposes_values(self):
        result = analyze(self.manifest, self.root)
        row = result["experiments"][0]
        self.assertEqual(row["provenance"], "unverified_input_claim")
        self.assertNotIn("before", row["changes"][0])
        self.assertNotIn("after", row["changes"][0])
        self.assertEqual(result["hypotheses"][0]["synthetic_value_pairs"], [])

    def test_synthetic_label_on_form1_cannot_enable_raw_output(self):
        from tools.pc1x_discovery.engine import decode_reported_form1_frame
        vectors = Path("android/app/src/test/resources/research-codec-vectors.tsv").read_text(encoding="utf-8")
        frame = bytes.fromhex(next(line for line in vectors.splitlines() if line.startswith("frame1\t")).split("\t")[-1])
        self.write("frame.syx", frame)
        spec = self.spec("frame.syx", frame)
        spec.update(codec="pc1x_observed_form1", body_bytes=522, program="Synthetic")
        experiment = self.manifest["experiments"][0]
        experiment["before"] = spec
        experiment["after"] = copy.deepcopy(spec)
        parsed = decode_reported_form1_frame(frame, 522)
        modified = copy.deepcopy(parsed)
        modified_body = bytearray(modified["decoded_body"])
        modified_body[474] ^= 0x20
        modified["decoded_body"] = bytes(modified_body)
        with patch("tools.pc1x_discovery.engine.decode_reported_form1_frame", side_effect=[parsed, modified]):
            result = analyze(self.manifest, self.root)
        self.assertNotIn("before", result["experiments"][0]["changes"][0])
        self.assertNotIn("after", result["experiments"][0]["changes"][0])
        self.assertEqual(result["hypotheses"][0]["synthetic_value_pairs"], [])


if __name__ == "__main__":
    unittest.main()
