#!/usr/bin/env python3
"""Read-only evidence inventory. Does not generate, alter or transmit Programs."""
import argparse
import json
from collections import Counter
from pathlib import Path

from build_pc1x_parameter_registry import MATRIX, category_for
from validate_pc1x_next_os101 import decode_reported_form1_frame


def audit(matrix, frame=None):
    fields = matrix['fields']
    if len(fields) != 56 or len({f['id'] for f in fields}) != 56:
        raise ValueError('unexpected registry')
    if matrix['general_android_write_allowlist'] or any(f['edit_allowed_in_android_general'] is not False for f in fields):
        raise ValueError('review required: nonempty allowlist')
    occupied = set()
    cards = []
    for f in fields:
        start, width = f['layer_relative_offset'], f['decoded_width_bytes']
        if not isinstance(start, int) or not isinstance(width, int) or start < 0 or width < 1 or start + width > 232:
            raise ValueError('invalid layer projection')
        occupied.update(range(start, start + width))
        cards.append({
            'id': f['id'], 'category': category_for(f['id']), 'role': f.get('field_role'),
            'relative_offset_candidate': start, 'width_candidate': width,
            'context': f.get('context'), 'mask': f.get('bit_mask_or_subfields'),
            'endianness': f.get('endianness'), 'range': f.get('valid_write_range'),
            'evidence': f.get('evidence_declared_in_atlas'), 'missing_proof': f.get('missing_proof'),
            'required_validation': ['one controlled parameter A/B per context and all-byte decoded diff',
                'verify observed packing and checksum without assuming fixed payload offset',
                'verify isolated device readback and byte-identical rollback only after explicit authorization',
                'establish range, masks, side effects and model/OS/algorithm dependencies before review'],
            'editable': False,
        })
    result = {'status': 'metadata only; not an editing authorization', 'candidate_count': len(fields),
        'writable_count': 0, 'category_counts': dict(sorted(Counter(c['category'] for c in cards).items())),
        'candidate_covered_layer_positions': len(occupied),
        'positions_without_candidate': [x for x in range(232) if x not in occupied],
        'position_note': 'Not in candidate list does not mean unused or individually unknown.',
        'program_header': '290-byte observed prefix; not a fully mapped structure',
        'applicability': 'Solar Lead alignment candidate; OS 1.01 reported observations only, OS 2.02 untested',
        'cards': cards}
    if frame is not None:
        parsed = decode_reported_form1_frame(frame, 1218)
        result['local_frame_metadata'] = {k: parsed[k] for k in ('frame_sha256', 'frame_bytes', 'prefix_bytes', 'decoded_body_bytes', 'checksum_verified', 'trailing_bits', 'trailing_value')}
        result['local_frame_metadata']['identity_warning'] = 'Checksum does not establish OS, Program identity, semantic validity or hardware compatibility.'
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--local-frame', type=Path, help='optional single frame; never included in output')
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    matrix = json.loads(MATRIX.read_text(encoding='utf-8'))
    result = audit(matrix, args.local_frame.read_bytes() if args.local_frame else None)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
