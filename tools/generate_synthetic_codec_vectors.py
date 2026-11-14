#!/usr/bin/env python3
"""Generate shared, wholly synthetic codec fixtures; never consumes device data."""
from pathlib import Path
from probe_sound_engine import encode_stream

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'android/app/src/test/resources/research-codec-vectors.tsv'

def frame(body):
    size = len(body)
    packed = encode_stream(body, 'msb')
    return bytes.fromhex('F0 07 00 78 09 01 0A 01 02') + bytes((size >> 14, (size >> 7) & 127, size & 127, 0)) + b'Synthetic\0\x01' + packed + bytes((sum(packed) & 127, 0xf7))

def generate():
    vectors = []
    for count in (1, 2, 3, 4):
        body = bytearray(290 + 232 * count)
        for i in range(count):
            start = 290 + i * 232
            for offset, value in ((183, 2 + i), (199, 0x7f), (226, i), (227, 0xfe)):
                body[start + offset] = value
        vectors.extend([(f'body{count}', 'body', str(count), bytes(body)), (f'frame{count}', 'frame', str(count), frame(body))])
    good = frame(bytes(522))
    bad_header = bytearray(good); bad_header[3] = 0x30
    bad_header_device = bytearray(good); bad_header_device[2] = 0x01
    bad_header_kind = bytearray(good); bad_header_kind[8] = 0x03
    bad_checksum = bytearray(good); bad_checksum[-2] = (bad_checksum[-2] + 1) & 127
    bad_padding = bytearray(good); bad_padding[-3] |= 1; bad_padding[-2] = (bad_padding[-2] + 1) & 127
    bad_form = bytearray(good); bad_form[23] = 2
    for name, value in [('header', bad_header), ('header_device', bad_header_device), ('header_kind', bad_header_kind), ('checksum', bad_checksum), ('padding', bad_padding), ('form', bad_form), ('truncated', good[:-1]), ('multiple', good + good), ('fragmented', good[:40] + b'\xf7\xf0' + good[40:])]:
        vectors.append((name, 'frame', 'error', bytes(value)))
    vectors.append(('short_body', 'body', 'error', bytes(521)))
    return ''.join('\t'.join((name, mode, expected, data.hex())) + '\n' for name, mode, expected, data in vectors)

if __name__ == '__main__':
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(generate(), encoding='ascii', newline='\n')
