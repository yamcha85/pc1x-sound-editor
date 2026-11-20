#!/usr/bin/env python3
"""Generate the Android read-only catalog from coordinator-maintained sources."""
import argparse
import json
from pathlib import Path

from build_pc1x_parameter_registry import MATRIX, ROOT, create_registry

DOCS = ROOT / 'coordination/coordinator-results/C-PC1X-025/inspection-projection.json'
OUTPUT = ROOT / 'android/app/src/main/assets/parameter_catalog.json'


def generate():
    registry = create_registry(json.loads(MATRIX.read_text(encoding='utf-8')))
    documentary = json.loads(DOCS.read_text(encoding='utf-8'))['records']
    ids = [row['id'] for row in documentary]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate documentary IDs')
    if any(row.get('editable') is not False or row.get('writeAuthorized') is not False or
           row.get('deviceReadVerified') is not False or row.get('binaryOffset') is not None or
           row.get('currentValue') is not None for row in documentary):
        raise ValueError('Documentary controls must not imply binary access or edits')
    return {'registry': registry, 'documentary_controls': documentary}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    generated = json.dumps(generate(), ensure_ascii=False, indent=2) + '\n'
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding='utf-8') != generated:
            raise SystemExit('Android catalog is stale; regenerate it')
        print('Android catalog matches source')
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(generated, encoding='utf-8')


if __name__ == '__main__':
    main()
