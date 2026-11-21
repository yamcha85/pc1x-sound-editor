"""Read-only offline validation of PC1X semantic metadata.
Usage: python -m tools.validate_pc1x_semantic_document PATH.json
Requires jsonschema; exits nonzero on missing dependency or any invalid data.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from tools.validate_pc1x_semantic_invariants import validate_semantic_invariants

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas/pc1x-semantic-contract-v1.schema.json"


def validate_document(document: object, schema: dict) -> list[str]:
    import jsonschema
    validator = jsonschema.Draft202012Validator(schema)
    errors = [f"schema: {e.message} at {list(e.absolute_path)}" for e in validator.iter_errors(document)]
    if not errors and isinstance(document, dict):
        errors.extend(validate_semantic_invariants(document))
    return sorted(errors)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate PC1X semantic metadata (read-only)")
    parser.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    try:
        import jsonschema
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        document = json.loads(args.path.read_text(encoding="utf-8"))
        errors = validate_document(document, schema)
    except (ImportError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"VALIDATION ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print(f"INVALID: {error}", file=sys.stderr)
        return 1
    print("VALID: semantic metadata only; NOT authorization to write PC1X")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
