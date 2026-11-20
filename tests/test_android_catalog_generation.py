import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from generate_android_parameter_catalog import OUTPUT, generate


class AndroidCatalogGenerationTest(unittest.TestCase):
    def test_asset_matches_sources_and_fails_closed(self):
        actual = json.loads(OUTPUT.read_text(encoding='utf-8'))
        self.assertEqual(actual, generate())
        registry = actual['registry']
        self.assertEqual(registry['candidate_count'], 56)
        self.assertEqual(registry['writable_count'], 0)
        self.assertEqual(len({p['id'] for p in registry['parameters']}), 56)
        self.assertTrue(all(not p['access']['can_stage_edit'] for p in registry['parameters']))
        docs = actual['documentary_controls']
        self.assertEqual(len(docs), 27)
        self.assertTrue(all(x['binaryOffset'] is None and x['currentValue'] is None for x in docs))


if __name__ == '__main__':
    unittest.main()
