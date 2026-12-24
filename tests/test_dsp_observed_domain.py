import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools.dsp_observed_domain import DOMAINS, FIELDS, MODEL, _checked_counts, _summarize, summarize, summarize_from_files, summarize_layer, verified_replay
from tools.inspect_dsp_context_v013 import published_dsp_advisory

RESEARCH = (Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch"
            if os.environ.get("LOCALAPPDATA") else None)
IMAGE = RESEARCH / "PC1X-153/firmware.bin" if RESEARCH else None
PROVENANCE = RESEARCH / "PC1X-064/object-provenance-final.json" if RESEARCH else None


class DSPObservedDomainTest(unittest.TestCase):
    def test_published_bounds_guarantee_overlap_not_exact_count(self):
        result = summarize(MODEL, "1.01", 1, 2, 60)
        self.assertEqual(result["status"], "observed")
        self.assertEqual(result["joint_support_bounds"], [25, 99])
        self.assertFalse(result["editing_authorized"])

    def test_marginal_membership_does_not_prove_pair(self):
        result = summarize(MODEL, "1.01", 1, 3, 15)
        self.assertEqual(result["status"], "unknown")
        self.assertEqual(result["joint_support_bounds"], [0, 23])

    def test_absence_does_not_prove_incompatibility(self):
        for triple in [(2, 2, 60), (1, 2, 255)]:
            with self.subTest(triple=triple):
                result = summarize(MODEL, "1.01", *triple)
                self.assertEqual(result["status"], "not_observed")
                self.assertEqual(result["compatibility"], "unknown")
                self.assertFalse(result["editing_authorized"])
        self.assertEqual("unknown", summarize(MODEL, "1.01", 3, 2, 60)["status"])

    def test_algorithm_four_low_support(self):
        result = summarize(MODEL, "1.01", 4, 23, 42)
        self.assertEqual(result["joint_support_bounds"], [3, 3])
        self.assertTrue(result["low_algorithm_support"])

    def test_missing_counts_not_invented(self):
        result = summarize(MODEL, "1.01", 1, 9, 60)
        self.assertEqual(result["dsp1_support_bounds"], [1, 3])
        self.assertEqual(result["status"], "unknown")

    def test_wrong_context_or_invalid_code(self):
        for model, os_version, triple in [
            ("PC2", "1.01", (1, 2, 60)), (MODEL, "2.02", (1, 2, 60)),
            (MODEL, "UNKNOWN", (1, 2, 60)), (MODEL, "1.01", (True, 2, 60)),
            (MODEL, "1.01", (1, [], 60)), (MODEL, "1.01", (1, 2, -1)),
            (MODEL, "1.01", (1, 2, 60.0)), (MODEL, "1.01", (1, 2, None)),
        ]:
            with self.subTest(triple=triple):
                result = summarize(model, os_version, *triple)
                self.assertEqual(result["status"], "unknown")
                self.assertIsNone(result["joint_support_bounds"])
                self.assertFalse(result["editing_authorized"])

    def test_all_published_domain_pairs_have_consistent_bounds(self):
        for alg, (total, left, right) in DOMAINS.items():
            for a in left:
                for b in right:
                    out = summarize(MODEL, "1.01", alg, a, b)
                    lo, hi = out["joint_support_bounds"]
                    self.assertLessEqual(0, lo)
                    self.assertLessEqual(lo, hi)
                    self.assertLessEqual(hi, total)
                    planner = published_dsp_advisory(MODEL, "1.01", alg, a, b)
                    self.assertEqual(planner["status"], out["status"])
                    self.assertEqual(planner["joint_support_bounds"], out["joint_support_bounds"])

    def test_arbitrary_counts_cannot_claim_pinned_replay(self):
        with self.assertRaises(TypeError):
            summarize(MODEL, "1.01", 1, 2, 60, replay={})
        out = _summarize(MODEL, "1.01", 1, 2, 60, replay={})
        self.assertEqual(out["method"], "supplied_counts_unverified")
        self.assertEqual(out["scope"], "supplied_unverified_counts")
        self.assertIn("unverified", out["reason"])
        with self.assertRaises((OSError, ValueError)):
            summarize_from_files(MODEL, "1.01", 1, 2, 60, Path("missing.bin"), Path("missing.json"))
        with tempfile.TemporaryDirectory() as directory:
            image = Path(directory) / "image.bin"
            provenance = Path(directory) / "provenance.json"
            image.write_bytes(b"not a pinned image")
            provenance.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "input verification failed"):
                summarize_from_files(MODEL, "1.01", 1, 2, 60, image, provenance)

    def test_inspector_adapter(self):
        profile = {"model": MODEL, "os": "1.01"}
        layer = {"fields": {key: {"raw": {"status": "known", "value": val}}
                            for key, val in zip(FIELDS, (4, 23, 42))}}
        self.assertEqual(summarize_layer(profile, layer)["status"], "observed")
        layer["fields"].pop(FIELDS[0])
        self.assertEqual(summarize_layer(profile, layer)["status"], "unknown")

    def test_replay_exact_pairs_and_reject_incomplete_or_inconsistent_rows(self):
        # Synthetic miniature corpus, expressly not a PC1X observation.
        with patch("tools.dsp_observed_domain.DOMAINS", {1: (3, {2: 2, 3: 1}, {4: 2, 5: 1})}):
            rows = [dict(zip(FIELDS, triple)) for triple in [(1, 2, 4), (1, 2, 5), (1, 3, 4)]]
            counts = _checked_counts(rows)
            out = _summarize(MODEL, "1.01", 1, 3, 5, replay=counts)
            self.assertEqual(out["status"], "not_observed")
            self.assertEqual(out["joint_support_bounds"], [0, 0])
            self.assertEqual(out["method"], "supplied_counts_unverified")
            out = _summarize(MODEL, "1.01", 1, 2, 4, replay=counts)
            self.assertEqual(out["joint_support_bounds"], [1, 1])
            with self.assertRaisesRegex(ValueError, "layer count"):
                _checked_counts(rows[:-1])
            with self.assertRaisesRegex(ValueError, "support mismatch"):
                _checked_counts([rows[0], rows[0], rows[2]])
            with self.assertRaisesRegex(ValueError, "incomplete"):
                _checked_counts([{}])

    @unittest.skipUnless(IMAGE and PROVENANCE and IMAGE.is_file() and PROVENANCE.is_file(),
                         "pinned private OS1.01 corpus and provenance required")
    def test_pinned_factory_replay_resolves_every_pair_and_respects_bounds(self):
        counts = verified_replay(IMAGE, PROVENANCE)
        self.assertEqual(sum(counts.values()), 416)
        verified = summarize_from_files(MODEL, "1.01", 1, 2, 60, IMAGE, PROVENANCE)
        self.assertEqual(verified["method"], "pinned_corpus_replay")
        self.assertEqual(verified["joint_support_bounds"], [counts.get((1, 2, 60), 0)] * 2)
        for alg, (_, left, right) in DOMAINS.items():
            for a in left:
                for b in right:
                    marginal = summarize(MODEL, "1.01", alg, a, b)
                    exact = _summarize(MODEL, "1.01", alg, a, b, replay=counts)
                    n = counts.get((alg, a, b), 0)
                    lo, hi = marginal["joint_support_bounds"]
                    self.assertLessEqual(lo, n)
                    self.assertLessEqual(n, hi)
                    self.assertEqual(exact["joint_support_bounds"], [n, n])
                    self.assertEqual(exact["status"], "observed" if n else "not_observed")
                    self.assertFalse(exact["editing_authorized"])

    def test_cli_json_and_no_export(self):
        path = Path(__file__).resolve().parents[1] / "tools/dsp_observed_domain.py"
        command = [sys.executable, str(path), "--os", "1.01", "1", "2", "60"]
        result = subprocess.run(command, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["status"], "observed")
        result = subprocess.run(command + ["--export"], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()
