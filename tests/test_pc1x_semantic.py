import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from jsonschema import Draft202012Validator

from tools.pc1x_discovery.semantic import infer, public_summary


class SemanticTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.discovery = dict(schema_version="pc1x-discovery-experiments/1", experiments=[])
        self.annotations = []

    def pair(self, ident, x, y, labels, *, width=1, group="fit", split="fit", marker=0, induced=False,
             os="synthetic-os", kind="numeric", condition="synthetic-control"):
        def spec(tag, code, extra):
            body = bytearray(522)
            body[0] = marker
            body[300:300+width] = code.to_bytes(width, "big")
            if extra:
                body[310] = 1
            name = ident + tag
            (self.root / name).write_bytes(body)
            return dict(path=name, sha256=hashlib.sha256(body).hexdigest(), bytes=len(body), codec="decoded_body",
                        body_bytes=len(body), program="toy", slot="toy slot", os=os, layer=0,
                        algorithm="toy algorithm", timestamp=None)
        self.discovery["experiments"].append(dict(id=ident, action="edit toy", layout="pc1x_observed_290_232",
            source="SYNTHETIC", confounders=[], before=spec("-a", x, False), after=spec("-b", y, induced)))
        self.annotations.append(dict(experiment=ident, candidate="toy.field", offset=300, width=width,
            kind=kind, unit="toy unit", condition=condition, before=labels[0], after=labels[1],
            capture_group=group, split=split))

    def report(self):
        return infer(self.discovery, self.annotations, self.root)

    def test_signed_affine_and_wrong_holdout_model(self):
        self.pair("train1", 253, 254, ("-3/2", "-1"))
        self.pair("train2", 254, 255, ("-1", "-1/2"))
        self.pair("test", 0, 2, ("0", "1"), group="test", split="holdout", marker=7)
        result = self.report()
        case = result["cases"][0]
        signed = next(m for m in case["models"] if m["formula"].get("mask") == 255 and m["formula"]["signed"])
        wrong = next(m for m in case["models"] if m["formula"].get("mask") == 255 and not m["formula"]["signed"])
        self.assertEqual(signed["formula"]["scale"], "1/2")
        self.assertEqual(signed["holdout"], dict(support=2, contradictions=0, untested=0))
        self.assertEqual(wrong["holdout"]["contradictions"], 2)
        self.assertEqual(result, self.report())
        schema = json.loads(Path("schemas/pc1x-semantic-codec.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(result)

    def test_packed_bias_candidates_and_ambiguity(self):
        self.pair("a", 0x81, 0x85, ("2", "3"))
        self.pair("b", 0x85, 0x89, ("3", "4"))
        self.pair("hold", 0x8d, 0x91, ("5", "6"), group="test", split="holdout", marker=2)
        result = self.report()
        case = result["cases"][0]
        found = [m for m in case["models"] if m["formula"].get("shift") == 2
                 and m["formula"].get("bias") == "2" and m["holdout"]["support"] == 2]
        self.assertTrue(found)
        self.assertEqual(case["confidence"], "ambiguous")
        self.assertGreater(result["next_experiments"][0]["gain"], 1)

    def test_little_endian_affine_candidate(self):
        self.pair("a", 0xff00, 0x0001, ("255", "256"), width=2)
        self.pair("b", 0x0001, 0x0f01, ("256", "271"), width=2)
        self.pair("hold", 0x2001, 0x3001, ("288", "304"), width=2, split="holdout", group="test", marker=3)
        models = self.report()["cases"][0]["models"]
        self.assertTrue(any(m["formula"].get("endian") == "little" and m["formula"].get("mask") == 65535
                            and m["holdout"]["support"] == 2 for m in models))
        self.assertFalse(any(m["formula"].get("endian") == "big" and m["formula"].get("mask") == 65535
                             for m in models))

    def test_enum_counts_unseen_labels_and_repeated_capture(self):
        self.pair("a", 6, 9, ("one", "two"), kind="enum")
        self.pair("b", 9, 12, ("two", "three"), kind="enum")
        self.pair("hold", 9, 14, ("two", "four"), kind="enum", group="test", split="holdout", marker=4)
        case = self.report()["cases"][0]
        self.assertEqual(case["duplicate_observations"], 1)
        self.assertEqual(case["models"][0]["formula"]["kind"], "enum")
        self.assertEqual(case["models"][0]["holdout"], dict(support=1, contradictions=0, untested=1))

    def test_shared_group_or_capture_taints_entire_holdout_group(self):
        self.pair("a", 1, 2, ("1", "2"))
        self.pair("b", 2, 3, ("2", "3"), group="leak", split="holdout")
        self.pair("c", 4, 5, ("4", "5"), group="leak", split="holdout", marker=4)
        self.pair("d", 6, 7, ("6", "7"), group="fit", split="holdout", marker=5)
        case = self.report()["cases"][0]
        self.assertEqual(case["leaking_holdout_pairs"], 3)
        self.assertEqual(case["holdout_points"], 0)
        self.assertEqual(case["confidence"], "insufficient")

    def test_duplicate_code_and_label_with_unrelated_body_changes_counts_once(self):
        self.pair("fit", 1, 2, ("1", "2"))
        self.pair("hold-one", 3, 4, ("3", "4"), group="a", split="holdout", marker=1)
        self.pair("hold-two", 3, 4, ("3", "4"), group="b", split="holdout", marker=2)
        case = self.report()["cases"][0]
        self.assertEqual(case["holdout_capture_points"], 4)
        self.assertEqual(case["holdout_groups"], 2)
        self.assertEqual(case["holdout_points"], 2)
        self.assertEqual(case["duplicate_observations"], 0)

    def test_context_errors_induced_and_unknown_are_separate(self):
        self.pair("a", 1, 2, ("1", "2"))
        self.pair("other-condition", 3, 4, ("3", "4"), condition="different selector")
        self.pair("other-os", 1, 2, ("1", "2"), os="other")
        self.pair("unknown", 2, 3, ("2", None))
        self.pair("induced", 3, 4, ("3", "4"), induced=True)
        self.pair("confounded", 5, 6, ("5", "6"))
        self.discovery["experiments"][-1]["confounders"] = ["two controls changed"]
        cases = self.report()["cases"]
        self.assertEqual(len(cases), 3)
        self.assertTrue(all(c["fit_points"] == 2 for c in cases))
        found = next(c for c in cases if c["rejected_pairs"])
        self.assertEqual(found["rejection_reasons"], dict(confounded=1, outside_field=1, unknown_semantics=1))

    def test_contradiction_and_public_summary_exclude_private_content(self):
        self.pair("private-label", 3, 7, ("-9", "3"))
        self.pair("another", 3, 8, ("5", "7"), marker=1)
        result = self.report()
        case = result["cases"][0]
        self.assertEqual(case["contradictory_codes"], 1)
        self.assertEqual(case["confidence"], "contradicted")
        altered = copy.deepcopy(result)
        altered["cases"][0].update(candidate="private", program="private", mask=12345, semantic_value="private")
        published = public_summary(altered)
        self.assertEqual(published, public_summary(result))
        self.assertEqual(published["case_counts"]["contradicted"], 1)
        self.assertNotIn("private", json.dumps(published))

    def test_cli_selects_private_report_or_strict_summary(self):
        self.pair("synthetic-reference", 3, 7, ("3", "7"))
        input_path = self.root / "input.json"
        output_path = self.root / "output.json"
        input_path.write_text(json.dumps(dict(schema_version="pc1x-semantic-input/1",
                                              discovery=self.discovery, annotations=self.annotations)))
        command = [sys.executable, "-m", "tools.pc1x_discovery.semantic", str(input_path), str(output_path)]
        schema = json.loads(Path("schemas/pc1x-semantic-codec.schema.json").read_text())
        for switches, expected in (([], self.report()), (["--public-summary"], public_summary(self.report()))):
            subprocess.run(command + switches, check=True, capture_output=True)
            received = json.loads(output_path.read_text())
            Draft202012Validator(schema).validate(received)
            self.assertEqual(received, expected)
            output_path.unlink()
        (self.root / ".git").mkdir()
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("local_only", result.stderr)
