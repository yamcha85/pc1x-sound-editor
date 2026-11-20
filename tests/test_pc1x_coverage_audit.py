import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from audit_pc1x_coverage import audit
from generate_synthetic_codec_vectors import frame


class CoverageAuditTest(unittest.TestCase):
    def setUp(self):
        self.matrix = json.loads((ROOT / 'evidence/pc1x-edit-allowlist-matrix-v0.14.json').read_text(encoding='utf-8'))

    def test_coverage_and_no_unjustified_permissions(self):
        report = audit(self.matrix)
        self.assertEqual(56, len(report['cards']))
        self.assertEqual(0, report['writable_count'])
        self.assertTrue(all(not c['editable'] for c in report['cards']))
        self.assertEqual(232, report['candidate_covered_layer_positions'] + len(report['positions_without_candidate']))

    def test_synthetic_frame_metadata_and_checksum_failure(self):
        data = frame(bytes(1218))
        result = audit(self.matrix, data)
        self.assertTrue(result['local_frame_metadata']['checksum_verified'])
        self.assertNotIn('decoded_body', result['local_frame_metadata'])
        damaged = bytearray(data); damaged[-2] ^= 1
        with self.assertRaises(ValueError): audit(self.matrix, bytes(damaged))

    def test_rejects_promotion(self):
        m = copy.deepcopy(self.matrix); m['fields'][0]['edit_allowed_in_android_general'] = True
        with self.assertRaises(ValueError): audit(m)


if __name__ == '__main__': unittest.main()
