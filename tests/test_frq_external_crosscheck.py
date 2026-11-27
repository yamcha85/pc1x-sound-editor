import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.pc1x_discovery.frq_external_crosscheck import blob_id, coarse, depth, definitions, run


class FrqCrosscheckTests(unittest.TestCase):
    def test_git_blob_hash_uses_git_header(self):
        sample = b"synthetic\n"
        self.assertEqual(blob_id(sample), hashlib.sha1(b"blob 10\0" + sample).hexdigest())

    def test_depth_domain_and_shift(self):
        synthetic_table = list(range(255))
        self.assertIsNone(depth(synthetic_table, -128))
        self.assertEqual(depth(synthetic_table, -127), 0)
        self.assertEqual(depth(synthetic_table, 0), 127)
        self.assertNotEqual(depth(synthetic_table, 0), depth(synthetic_table, 1))
        self.assertEqual(depth(synthetic_table, 127), 254)

    def test_coarse_signed_wrap_on_synthetic_labels(self):
        labels = [f"note{i}:" for i in range(12)]
        self.assertEqual(coarse(0, 48, 127, labels), "note0:4")
        self.assertEqual(coarse(255, 48, 127, labels), "note11:3")
        self.assertNotEqual(coarse(0, 48, 127, labels), coarse(1, 48, 127, labels))

    def test_unknown_sources_fail_closed(self):
        with self.assertRaises(ValueError):
            definitions("unrelated", "unrelated")
        with TemporaryDirectory() as root:
            files = [Path(root) / f"input{i}" for i in range(3)]
            for file in files:
                file.write_text("synthetic", encoding="utf-8")
            with self.assertRaises(ValueError):
                run(*files)


if __name__ == "__main__":
    unittest.main()
