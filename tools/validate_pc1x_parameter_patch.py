#!/usr/bin/env python3
"""Validate external AI PC1X parameter proposals OFFLINE, refusing all device edits.

No MIDI, Program writes, SysEx serialization, remote service or MCP. The field
registry is generated independently of the untrusted patch. All proposals are
dry-run only and always return can_apply=False at v0.1.
"""
import argparse
import json
import math
import re
from pathlib import Path

from build_pc1x_parameter_registry import create_registry, MATRIX

ROOT = Path(__file__).resolve().parents[1]
PATCH_SCHEMA = ROOT / "schemas/pc1x-ai-parameter-patch.schema.json"
ROOT_KEYS = {"schema_version", "instrument", "mode", "source_program", "changes", "author", "notes"}
SOURCE_KEYS = {"os_version", "program_identity", "sha256"}
CHANGE_KEYS = {"parameter_id", "layer_index", "expected_current_value", "proposed_value", "reason"}
SHA = re.compile(r"^[a-f0-9]{64}$")
MAX_JSON_DEPTH = 32

def _exceeds_json_depth(text, maximum=MAX_JSON_DEPTH):
    """Bound JSON container nesting before calling the recursive stdlib parser.

    Braces inside quoted strings are data, not structure. Syntax validation is
    still delegated to json.loads; this scan only enforces the resource limit.
    """
    depth = 0
    quoted = False
    escaped = False
    for char in text:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
            continue
        if char == '"':
            quoted = True
        elif char in "[{":
            depth += 1
            if depth > maximum:
                return True
        elif char in "]}":
            depth -= 1
    return False

def _kind(value):
    if type(value) is bool:
        return "bool"
    if type(value) is int:
        return "int"
    if type(value) is float and math.isfinite(value):
        return "float"
    if type(value) is str:
        return "str"
    return "invalid"

def _issue(code, message, index=None):
    issue = {"code": code, "message": message}
    if index is not None:
        issue["change_index"] = index
    return issue

def validate_patch(patch, *, registry=None, snapshot_hash=None, observed_values=None):
    """Produce structured, non-actionable findings. Never trusts patch claims of editability.

    snapshot_hash and observed_values are optional local check references. Passing
    either does NOT grant write privileges or imply physical validation.
    """
    if registry is None:
        matrix = json.loads(MATRIX.read_text(encoding="utf-8"))
        registry = create_registry(matrix)
    entries = {entry["id"]: entry for entry in registry["parameters"]}
    issues = []
    changes = []

    if not isinstance(patch, dict):
        return {"schema_version": "0.1", "can_apply": False,
                "status": "invalid", "issues": [_issue("invalid_object", "patch must be an object")],
                "changes": []}
    extra = set(patch) - ROOT_KEYS
    required = {"schema_version", "instrument", "mode", "source_program", "changes"}
    missing = required - set(patch)
    if extra:
        issues.append(_issue("unexpected_keys", "Unexpected patch keys: " + ", ".join(sorted(extra))))
    if missing:
        issues.append(_issue("missing_keys", "Missing patch keys: " + ", ".join(sorted(missing))))
    if patch.get("schema_version") != "0.1":
        issues.append(_issue("schema_version", "only v0.1 is supported"))
    if patch.get("instrument") != "Kurzweil PC1X internal sound engine":
        issues.append(_issue("wrong_instrument", "patch must target PC1X internal engine"))
    if patch.get("mode") != "dry_run":
        issues.append(_issue("non_dry_run", "only dry_run proposals can be inspected"))
    for key in ("author", "notes"):
        if key in patch and not isinstance(patch[key], str):
            issues.append(_issue("invalid_metadata", key + " must be text"))

    source = patch.get("source_program")
    source_valid = False
    if not isinstance(source, dict):
        issues.append(_issue("invalid_source", "source_program must identify a source snapshot"))
    else:
        if set(source) != SOURCE_KEYS:
            issues.append(_issue("invalid_source_fields", "source_program requires only os_version/program_identity/sha256"))
        if not all(isinstance(source.get(k), str) and source[k].strip()
                   for k in ("os_version", "program_identity")):
            issues.append(_issue("invalid_source_identity", "source OS and Program must be nonblank"))
        raw_hash = source.get("sha256")
        if not isinstance(raw_hash, str) or SHA.fullmatch(raw_hash) is None:
            issues.append(_issue("invalid_source_hash", "source_program.sha256 must be a lowercase SHA-256"))
        elif snapshot_hash is None:
            issues.append(_issue("unverified_source_snapshot", "No locally verified source snapshot supplied"))
        elif raw_hash != snapshot_hash:
            issues.append(_issue("source_hash_mismatch", "Source SHA-256 does not match the local snapshot"))
        else:
            source_valid = True
        # A text label like '1.01' is metadata, not evidence of compatible PC1X firmware.
        issues.append(_issue("os_unverified", "OS and Program field compatibility need independent evidence"))

    incoming = patch.get("changes")
    if not isinstance(incoming, list):
        issues.append(_issue("invalid_changes", "changes must be an array"))
        incoming = []
    if len(incoming) > 256:
        issues.append(_issue("too_many_changes", "At most 256 proposed changes per dry-run"))
        incoming = incoming[:256]

    seen = set()
    for index, change in enumerate(incoming):
        entry = {"change_index": index, "status": "blocked", "issues": []}
        problems = entry["issues"]
        if not isinstance(change, dict):
            problems.append(_issue("invalid_change", "each change must be an object", index))
            changes.append(entry)
            continue
        if set(change) - CHANGE_KEYS:
            problems.append(_issue("unexpected_change_keys", "Unknown or raw-byte patch keys are forbidden", index))
        missing_change = {"parameter_id", "layer_index", "expected_current_value", "proposed_value"} - set(change)
        if missing_change:
            problems.append(_issue("missing_change_keys", "Required keys absent: "+", ".join(sorted(missing_change)), index))
        pid = change.get("parameter_id")
        layer = change.get("layer_index")
        if not isinstance(pid, str) or not pid:
            problems.append(_issue("invalid_parameter_id", "parameter_id must be nonblank text", index))
        elif pid not in entries:
            problems.append(_issue("unknown_parameter", "Parameter ID is absent from local registry", index))
        if type(layer) is not int or not 0 <= layer <= 3:
            problems.append(_issue("invalid_layer", "layer_index must be an integer from 0 to 3", index))
        if isinstance(pid, str) and type(layer) is int:
            identifier = (pid, layer)
            if identifier in seen:
                problems.append(_issue("duplicate_target", "Same parameter and layer proposed more than once", index))
            seen.add(identifier)
        expected = change.get("expected_current_value")
        proposed = change.get("proposed_value")
        e_kind, p_kind = _kind(expected), _kind(proposed)
        if e_kind == "invalid" or p_kind == "invalid":
            problems.append(_issue("invalid_value", "Values must be finite JSON primitive scalar", index))
        elif e_kind != p_kind and not {e_kind, p_kind}.issubset({"int", "float"}):
            problems.append(_issue("type_mismatch", "expected_current_value/proposed_value have incompatible types", index))
        elif expected == proposed:
            problems.append(_issue("no_change", "Proposal does not change the value", index))
        if "reason" in change and not isinstance(change["reason"], str):
            problems.append(_issue("invalid_reason", "reason must be text", index))
        if isinstance(pid, str) and pid in entries:
            f = entries[pid]
            if f["access"]["mode"] not in ("offline_edit_verified", "device_write_verified") \
                    or not f["access"]["can_stage_edit"]:
                problems.append(_issue("not_editable", "Local evidence does not authorize editing this parameter", index))
            if f["value_constraints"]["valid_write_range"] is None:
                problems.append(_issue("no_verified_value_range", "No PC1X value range verified for this field", index))
        if observed_values is None:
            problems.append(_issue("expected_value_unverified", "Current value not verified against local snapshot", index))
        elif isinstance(pid, str) and type(layer) is int:
            key = (pid, layer)
            if key not in observed_values or observed_values[key] != expected:
                problems.append(_issue("expected_value_mismatch", "Local current value differs from precondition or is missing", index))
        entry["parameter_id"] = pid if isinstance(pid, str) else None
        entry["layer_index"] = layer if type(layer) is int else None
        changes.append(entry)
    if not changes and isinstance(incoming, list):
        issues.append(_issue("no_changes", "No changes proposed; nothing to edit"))
    # v0.1 has no approved encoder/transport, so no successful operational path.
    issues.append(_issue("dry_run_only", "This tool never creates Program, SysEx or hardware actions"))
    return {
        "schema_version": "0.1",
        "can_apply": False,
        "status": "blocked" if changes else "invalid",
        "source_snapshot_verified_for_comparison": source_valid,
        "issues": issues,
        "changes": changes,
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("patch", type=Path, help="JSON file supplied by user or external AI")
    args = parser.parse_args()
    try:
        raw = args.patch.read_text(encoding="utf-8")
        if _exceeds_json_depth(raw):
            raise ValueError("JSON nesting exceeds the supported limit")
        data = json.loads(raw)
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        result = {"schema_version": "0.1", "can_apply": False, "status": "invalid",
                  "issues": [_issue("invalid_json", "Patch file is not readable valid JSON")],
                  "changes": []}
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 2
    print(json.dumps(validate_patch(data), indent=2, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
