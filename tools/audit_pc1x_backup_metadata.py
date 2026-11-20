#!/usr/bin/env python3
"""Read-only comparison; returns metadata only, never frame or parameter bytes."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'viewer'))
sys.path.insert(0, str(ROOT / 'tools'))
import model
from validate_pc1x_next_os101 import read_single_sysex, decode_reported_form1_frame
from inspect_pc1x_program_layers import inspect_frame


def audit(path, expected_hash):
    path = Path(path)
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    if before != expected_hash:
        raise ValueError('Input does not match authorized baseline hash')
    viewer = model.open_sysex(path)
    frame = read_single_sysex(path)
    decoded = decode_reported_form1_frame(frame)
    legacy = inspect_frame(frame)
    atlas = json.loads((ROOT / 'schemas/pc1x-layer-field-atlas-v0.14.json').read_text(encoding='utf-8'))
    counts, mismatches = [], 0
    for i, layer in enumerate(viewer['layers']):
        rows = {row['description']: row for row in layer['fields']}
        count = 0
        for field in atlas['fields']:
            rel, width = field.get('relative_offset'), field.get('width_bytes')
            if not isinstance(rel, int) or not isinstance(width, int) or width < 1 or rel < 0 or rel + width > 232:
                continue
            expected = decoded['decoded_body'][290 + 232*i + rel:290 + 232*i + rel + width].hex(' ').upper()
            row = rows.get(field['id']); count += 1
            mismatches += int(row is None or row['raw_hex'] != expected)
        counts.append(count)
    after = hashlib.sha256(path.read_bytes()).hexdigest()
    if before != after:
        raise ValueError('Input changed during audit')
    return {'sha256_before': before, 'sha256_after': after, 'frame_bytes': viewer['input_bytes'],
            'decoded_body_bytes': viewer['body_bytes'], 'candidate_layers': viewer['layer_count'],
            'program_name_present': bool(viewer['name']), 'viewer_checksum_passed': True,
            'legacy_checksum_passed': legacy['checksum_ok'], 'legacy_layer_count': legacy['candidate_layer_count'],
            'candidate_rows_compared_per_layer': counts, 'raw_row_mismatches': mismatches,
            'caveat': 'Viewer and legacy tools share the low-level decoder; not an independent decoder. OS not determined by bytes.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path); parser.add_argument('--expected-sha256', required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.input, args.expected_sha256), indent=2))


if __name__ == '__main__': main()
