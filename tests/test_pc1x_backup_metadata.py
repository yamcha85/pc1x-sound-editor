import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from audit_pc1x_backup_metadata import audit
from generate_synthetic_codec_vectors import frame


class BackupMetadataTest(unittest.TestCase):
    def test_synthetic_frame_readonly_and_wrong_hash_rejected(self):
        data = frame(bytes(1218)); digest = hashlib.sha256(data).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'synthetic.syx'; path.write_bytes(data)
            result = audit(path, digest)
            self.assertEqual(result['sha256_before'], result['sha256_after'])
            self.assertEqual(result['candidate_layers'], 4)
            self.assertEqual(result['candidate_rows_compared_per_layer'], [56]*4)
            self.assertEqual(result['raw_row_mismatches'], 0)
            self.assertNotIn('decoded_body', result)
            with self.assertRaises(ValueError): audit(path, '0'*64)
            self.assertEqual(path.read_bytes(), data)


if __name__ == '__main__': unittest.main()
