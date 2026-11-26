"""Read-only PC1X candidate Program viewer; no MIDI or binary output."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from diff_program_sysex import parse_raw_syx
from inspect_pc1x_program_layers import inspect_decoded_body
from inspect_dsp_context_v013 import inspect_dsp_context
from validate_pc1x_next_os101 import decode_reported_form1_frame

SIZES = (522, 754, 986, 1218)
ATLAS = ROOT / "schemas" / "pc1x-layer-field-atlas-v0.14.json"
NOTICE = ("Research only: PC2 editor labels are sampled, not PC1X sound verification. "
          "OS 1.01 layout is a candidate; OS 2.02 is unverified.")


def open_sysex(path: Path, *, pc2_algorithm2_confirmed: bool = False) -> dict:
    raw = Path(path).read_bytes()
    messages = parse_raw_syx(raw)
    if len(messages) != 1:
        raise ValueError("Expected exactly one raw SysEx frame")
    msg = messages[0]
    # This is the observed Program envelope, not a general Kurzweil validator.
    if len(msg) < 17 or msg[:9] != bytes.fromhex("F0 07 00 78 09 01 0A 01 02"):
        raise ValueError("Unsupported Program header")
    size = (msg[9] << 14) | (msg[10] << 7) | msg[11]
    if size not in SIZES:
        raise ValueError("Unsupported declared body size")
    try:
        end = msg.index(0, 13, -2)
    except ValueError as exc:
        raise ValueError("Program name terminator missing") from exc
    name_bytes = msg[13:end]
    if not name_bytes or any(c < 32 or c > 126 for c in name_bytes):
        raise ValueError("Invalid Program name")
    if end + 1 >= len(msg) - 2 or msg[end + 1] != 1:
        raise ValueError("Unsupported Program form")
    parsed = decode_reported_form1_frame(msg, size)
    if parsed['prefix_bytes'] != end + 2 or parsed['trailing_value'] != 0:
        raise ValueError("Incorrect encoded length or trailing bits")
    result = inspect_body(parsed['decoded_body'], pc2_algorithm2_confirmed=pc2_algorithm2_confirmed)
    result.update({'input_type': 'raw_sysex', 'name': name_bytes.decode('ascii'),
                   'input_bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
                   'checksum': 'passed observed packed-data rule',
                   'validation': 'observed header, size, form and checksum; not proof of device compatibility'})
    return result


def open_decoded(path: Path, *, pc2_algorithm2_confirmed: bool = False) -> dict:
    body = Path(path).read_bytes()
    result = inspect_body(body, pc2_algorithm2_confirmed=pc2_algorithm2_confirmed)
    result.update({'input_type': 'decoded_body', 'name': None, 'input_bytes': len(body),
                   'sha256': hashlib.sha256(body).hexdigest(),
                   'checksum': 'not applicable: decoded body has no frame',
                   'validation': 'body size only; no SysEx frame validated'})
    return result


def inspect_body(body: bytes, *, pc2_algorithm2_confirmed: bool = False) -> dict:
    if len(body) not in SIZES:
        raise ValueError('Unsupported decoded body size; expected 522, 754, 986 or 1218 bytes')
    overview = inspect_decoded_body(body)
    atlas = json.loads(ATLAS.read_text(encoding='utf-8'))
    layers = []
    for i in range(overview['candidate_layer_count']):
        start = 290 + i * 232
        ctx = inspect_dsp_context(body, i)
        rows = []
        for field in atlas['fields']:
            rel, width = field.get('relative_offset'), field.get('width_bytes')
            if not isinstance(rel, int) or not isinstance(width, int) or width < 1 or rel < 0 or rel + width > 232:
                continue
            label = None
            if rel == 183 and width == 1:
                label = ctx['dsp1_candidate']['pc2_editor_sample_label']
            if rel == 199 and width == 1 and pc2_algorithm2_confirmed:
                label = ctx['dsp2_candidate']['pc2_editor_sample_label_if_algorithm2']
                if body[start + 180] == 2 and body[start + rel] == 0x1B:
                    label = 'SW+SHP'
            if rel == 226 and width == 1:
                label = {0: '0 dB (PC2 sample)', 1: '6 dB (PC2 sample)', 2: '12 dB (PC2 sample)'}.get(body[start + rel])
            tiers = [x.get('tier') for x in field.get('evidence_levels', []) if x.get('tier')]
            rows.append({'description': field['id'], 'absolute_offset': start + rel,
                         'relative_offset': rel, 'raw_hex': body[start + rel:start + rel + width].hex(' ').upper(),
                         'pc2_sample_label': label, 'evidence_tiers': tiers or ['CANDIDATE']})
        # Always expose the three context bytes even if atlas field shape changes.
        for rel, desc in ((180, 'algorithm context candidate'), (183, 'DSP1 function candidate'),
                          (199, 'DSP2 function candidate'), (227, 'Clipping-related shared byte; bit 0x04 unknown')):
            if any(r['relative_offset'] == rel for r in rows):
                continue
            label = (ctx['dsp1_candidate']['pc2_editor_sample_label'] if rel == 183 else
                     ctx['dsp2_candidate']['pc2_editor_sample_label_if_algorithm2']
                     if rel == 199 and pc2_algorithm2_confirmed else None)
            rows.append({'description': desc, 'absolute_offset': start + rel, 'relative_offset': rel,
                         'raw_hex': f'{body[start + rel]:02X}', 'pc2_sample_label': label,
                         'evidence_tiers': ['EDITOR_PC2', 'PC1X_ALIGNMENT_CANDIDATE']})
        rows.sort(key=lambda row: (row['relative_offset'], row['description']))
        layers.append({'layer': i + 1, 'fields': rows})
    return {'body_bytes': len(body), 'layer_count': len(layers), 'layers': layers,
            'notice': NOTICE, 'pc2_algorithm2_user_confirmed': pc2_algorithm2_confirmed}


def export_report(source: Path, target: Path, report: dict) -> None:
    if target.suffix.lower() != '.json' or target.resolve() == source.resolve():
        raise ValueError('Choose a different .json file for the descriptive report.')
    if target.exists() and source.exists() and target.samefile(source):
        raise ValueError('The report destination refers to the open input file.')
    target.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
