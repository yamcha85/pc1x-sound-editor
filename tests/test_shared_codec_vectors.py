import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'viewer'))
sys.path.insert(0, str(ROOT / 'tools'))
import model
from generate_synthetic_codec_vectors import generate

class SharedCodecVectors(unittest.TestCase):
    def test_vectors_match_python_decoder(self):
        fixture = ROOT / 'android/app/src/test/resources/research-codec-vectors.tsv'
        self.assertEqual(fixture.read_text(encoding='ascii'), generate())
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'input'
            for line in generate().splitlines():
                name, mode, expected, payload = line.split('\t')
                path.write_bytes(bytes.fromhex(payload))
                with self.subTest(name=name):
                    if expected == 'error':
                        with self.assertRaises(ValueError):
                            (model.open_sysex if mode == 'frame' else model.open_decoded)(path)
                    else:
                        result = (model.open_sysex if mode == 'frame' else model.open_decoded)(path)
                        self.assertEqual(result['layer_count'], int(expected))
                        for i, layer in enumerate(result['layers']):
                            rows = {r['relative_offset']: r for r in layer['fields']}
                            self.assertEqual([rows[x]['raw_hex'] for x in (183,199,226,227)], [f'{2+i:02X}', '7F', f'{i:02X}', 'FE'])

if __name__ == '__main__': unittest.main()
