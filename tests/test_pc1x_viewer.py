import hashlib
import ast
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'viewer'))
sys.path.insert(0, str(ROOT / 'tools'))
import model
from probe_sound_engine import encode_stream


def frame(body):
    size = len(body)
    header = bytes.fromhex('F0 07 00 78 09 01 0A 01 02')
    header += bytes(((size >> 14) & 127, (size >> 7) & 127, size & 127, 0))
    packed = encode_stream(body, 'msb')
    return header + b'Synthetic\0\x01' + packed + bytes((sum(packed) & 127, 0xF7))


class ViewerModelTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'input.syx'

    def test_one_and_four_layer_offsets_and_unknown(self):
        for count in (1, 4):
            b = bytearray(290 + 232 * count)
            for i in range(count):
                start = 290 + 232 * i
                b[start + 180] = 2
                b[start + 183] = 0x33
                b[start + 199] = 0x13
                b[start + 227] = 0xFE
            result = model.inspect_body(bytes(b))
            self.assertEqual(result['layer_count'], count)
            for i, layer in enumerate(result['layers']):
                rows = {r['relative_offset']: r for r in layer['fields']}
                self.assertEqual(rows[183]['absolute_offset'], 290 + i * 232 + 183)
                self.assertEqual(rows[183]['pc2_sample_label'], 'PARA MID')
                self.assertIsNone(rows[199]['pc2_sample_label'])
                self.assertEqual(rows[227]['raw_hex'], 'FE')
            confirmed = model.inspect_body(bytes(b), pc2_algorithm2_confirmed=True)
            rows = {r['relative_offset']: r for r in confirmed['layers'][0]['fields']}
            self.assertEqual(rows[199]['pc2_sample_label'], 'SHAPER')
            b[290 + 183] = 0x7F
            rows = {r['relative_offset']: r for r in model.inspect_body(bytes(b))['layers'][0]['fields']}
            self.assertIsNone(rows[183]['pc2_sample_label'])

    def test_synthetic_frame_and_input_is_untouched(self):
        raw = frame(bytes(522))
        self.path.write_bytes(raw)
        before = hashlib.sha256(raw).hexdigest()
        result = model.open_sysex(self.path)
        self.assertEqual((result['name'], result['layer_count']), ('Synthetic', 1))
        self.assertIn('passed', result['checksum'])
        self.assertEqual(hashlib.sha256(self.path.read_bytes()).hexdigest(), before)

    def test_v014_pad_and_dsp2_samples(self):
        body = bytearray(522)
        body[290 + 180] = 2
        for raw, expected in ((0, '0 dB'), (1, '6 dB'), (2, '12 dB'), (3, None)):
            body[290 + 226] = raw
            body[290 + 199] = 0x1b
            rows = {r['relative_offset']: r for r in model.inspect_body(bytes(body), pc2_algorithm2_confirmed=True)['layers'][0]['fields']}
            self.assertEqual(rows[226]['pc2_sample_label'], expected + ' (PC2 sample)' if expected else None)
            self.assertEqual(rows[199]['pc2_sample_label'], 'SW+SHP')
        self.assertIsNone({r['relative_offset']: r for r in model.inspect_body(bytes(body))['layers'][0]['fields']}[199]['pc2_sample_label'])
        body[290 + 180] = 1
        self.assertIsNone({r['relative_offset']: r for r in model.inspect_body(bytes(body), pc2_algorithm2_confirmed=True)['layers'][0]['fields']}[199]['pc2_sample_label'])
        body[290 + 180], body[290 + 199] = 2, 0x7f
        self.assertIsNone({r['relative_offset']: r for r in model.inspect_body(bytes(body), pc2_algorithm2_confirmed=True)['layers'][0]['fields']}[199]['pc2_sample_label'])

    def test_reject_invalid_multi_truncated_and_wrong_checksum(self):
        good = frame(bytes(522))
        wrong_header = bytearray(good); wrong_header[3] = 0x30
        wrong_checksum = good[:-2] + bytes(((good[-2] + 1) & 127, 0xF7))
        fragmented = good[:40] + b'\xf7\xf0' + good[40:]
        for raw in (good + good, good[:-1], fragmented, wrong_header, wrong_checksum, b''):
            self.path.write_bytes(raw)
            with self.subTest(length=len(raw)), self.assertRaises(ValueError):
                model.open_sysex(self.path)

    def test_decoded_mode_and_missing_file(self):
        self.path.write_bytes(bytes(1218))
        result = model.open_decoded(self.path)
        self.assertEqual(result['layer_count'], 4)
        self.assertIn('no frame', result['checksum'])
        self.path.write_bytes(bytes(521))
        with self.assertRaises(ValueError):
            model.open_decoded(self.path)
        with self.assertRaises(FileNotFoundError):
            model.open_decoded(self.path.parent / 'missing')

    def test_json_export_preserves_the_open_input_and_its_aliases(self):
        original = bytes(522)
        source = self.path.with_suffix('.json')
        source.write_bytes(original)
        alias = source.with_name('alias.json')
        os.link(source, alias)
        report = model.open_decoded(source)
        for protected in (source, alias):
            with self.assertRaises(ValueError):
                model.export_report(source, protected, report)
            self.assertEqual(source.read_bytes(), original)
        target = source.with_name('report.json')
        model.export_report(source, target, report)
        self.assertEqual(json.loads(target.read_text(encoding='utf-8')), report)
        self.assertEqual(source.read_bytes(), original)

    def test_no_midi_or_network_dependencies(self):
        forbidden = {'mido', 'rtmidi', 'pygame', 'socket', 'requests', 'urllib', 'serial'}
        for path in (ROOT / 'viewer').glob('*.py'):
            tree = ast.parse(path.read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports = [alias.name.split('.')[0] for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    imports = [(node.module or '').split('.')[0]]
                else:
                    continue
                self.assertFalse(forbidden.intersection(imports), path.name)


if __name__ == '__main__':
    unittest.main()
