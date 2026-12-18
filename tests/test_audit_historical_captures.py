import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.audit_historical_captures import audit, classify, compare_chain, digest
from tools.probe_sound_engine import encode_stream
from tests.test_verify_program_identity import fixture


def variant(frame, body, header, offset):
    changed = bytearray(body)
    changed[offset] ^= 1
    packed = encode_stream(changed, "msb")
    return frame[:header] + packed + bytes((sum(packed) & 127, 247))


class HistoricalCaptureAuditTest(unittest.TestCase):
    def test_bad_program_and_unattested_selector(self):
        frame, _, _ = fixture()
        self.assertEqual(classify(frame)[0], "program_verified")
        self.assertEqual(classify(frame[:-1])[0], "invalid_envelope")
        self.assertEqual(classify(frame[:-2] + bytes((frame[-2] ^ 1, 247)))[0], "invalid_program")
        self.assertEqual(classify(frame[:7] + b"\x02\x00" + frame[9:])[0], "unattested_selector")

    def test_no_inferred_baseline_and_exact_or_inexact_restore(self):
        frame, body, header = fixture()
        changed = variant(frame, body, header, 300)
        other = variant(frame, body, header, 301)
        atlas = {"fields": [{"id": "synthetic", "absolute_offsets_per_layer": [[300]]}]}
        self.assertEqual(compare_chain(frame, changed, frame, False, atlas)["status"], "indeterminate_provenance")
        self.assertEqual(compare_chain(frame, changed, None, True, atlas)["status"], "indeterminate_provenance")
        result = compare_chain(frame, changed, frame, True, atlas)
        self.assertEqual(result["status"], "restore_exact")
        self.assertEqual(result["body_changes"][0]["atlas_ids"], ["synthetic"])
        self.assertEqual(result["body_changes"][0]["relative"], 10)
        result = compare_chain(frame, changed, other, True, atlas)
        self.assertEqual(result["status"], "restore_nonidentical")
        self.assertEqual(result["restore_body_changes"][0]["offset"], 301)

    def test_inventory_deduplicates_without_losing_roles(self):
        frame, body, header = fixture()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            inventory = []
            for index, raw in enumerate((frame, variant(frame, body, header, 300), frame)):
                p = root / f"PC1X-{index}-synthetic.syx"
                p.write_bytes(raw)
                Path(str(p) + ".properties").write_text(
                    f"fileName={p.name}\nsha256={digest(raw)}\nbyteCount={len(raw)}\n"
                    f"capturedAtMillis={index}\n", encoding="utf-8")
                inventory.append(dict(path=p.name, sha256=digest(raw), bytes=len(raw)))
            chain = dict(zip(("baseline", "variant", "restore"), [row["path"] for row in inventory]))
            chain["documented"] = True
            result = audit(root, inventory, [chain, chain], {"fields": []})
            self.assertEqual(result["summary"]["unique_hashes"], 2)
            self.assertEqual(len(result["records"][2]["documented_roles"]), 2)
            self.assertTrue(result["records"][2]["repeat"])
            self.assertFalse(result["comparisons"][0]["duplicate_pair"])
            self.assertTrue(result["comparisons"][1]["duplicate_pair"])
