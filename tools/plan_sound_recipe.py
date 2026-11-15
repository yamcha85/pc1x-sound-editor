#!/usr/bin/env python3
"""Conservative PC1X sound-intent planner. Never edits, renders, packs or sends."""
import json
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schemas/sound-design-brief.schema.json"
MATRIX = ROOT / "evidence/pc1x-edit-allowlist-matrix-v0.14.json"

CONTROL_GROUPS = {
    "lead": ["factory Program", "keymap", "filter/DSP", "pitch/LFO", "envelope", "FX"],
    "pad": ["factory Program", "layering", "envelope", "LFO", "filter", "FX"],
    "piano": ["factory Program", "keymap", "velocity", "FX"],
    "organ": ["factory Program", "envelope", "modulation", "FX"],
    "bass": ["factory Program", "filter", "envelope", "keymap"],
    "strings": ["factory Program", "layering", "envelope", "FX"],
    "brass": ["factory Program", "keymap", "envelope", "FX"],
    "hybrid": ["factory Programs", "Setup zones", "controller mapping"],
    "effects": ["factory Program", "DSP", "LFO/FUN", "FX"],
    "other": ["factory Program", "keymap", "FX"],
    "unknown": ["identify factory Program family", "performance controls"],
}

class BriefError(ValueError):
    pass

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def check_object(value, spec, label):
    if not isinstance(value, dict):
        raise BriefError(label + " must be an object")
    missing = set(spec.get("required", ())) - value.keys()
    extra = value.keys() - spec["properties"].keys()
    if missing or extra:
        raise BriefError(f"{label}: missing={sorted(missing)} extra={sorted(extra)}")
    return value

def plan(brief, schema=None, matrix=None):
    schema = schema if schema is not None else load(SCHEMA)
    matrix = matrix if matrix is not None else load(MATRIX)
    b = check_object(brief, schema, "brief")
    p = schema["properties"]
    if b["schema_version"] != "0.1" or b["target_instrument"] != "Kurzweil PC1X internal sound engine":
        raise BriefError("Only Sound Design Brief v0.1 for internal PC1X is supported")
    if not isinstance(b["request_text"], str) or not 1 <= len(b["request_text"].strip()) <= 3000:
        raise BriefError("request_text must be nonempty text")
    ref = check_object(b["reference"], p["reference"], "reference")
    if ref["kind"] not in p["reference"]["properties"]["kind"]["enum"]:
        raise BriefError("invalid reference type")
    if ref["kind"] == "user_provided_local_audio" and not ref.get("provenance"):
        raise BriefError("local audio requires provenance")
    for key, value in ref.items():
        if key != "kind" and (not isinstance(value, str) or not value.strip()):
            raise BriefError("invalid reference metadata " + key)
        if key == "evidence" and value not in p["reference"]["properties"]["evidence"]["enum"]:
            raise BriefError("invalid reference evidence")
    chars = check_object(b["characteristics"], p["characteristics"], "characteristics")
    for key, value in chars.items():
        rule = p["characteristics"]["properties"][key]
        if "enum" in rule and value not in rule["enum"]:
            raise BriefError("invalid descriptor " + key)
        if "minimum" in rule and (type(value) is not int or not rule["minimum"] <= value <= rule["maximum"]):
            raise BriefError("invalid range " + key)
        if key == "notes" and not isinstance(value, str):
            raise BriefError("notes must be text")
    for section in ("performance", "constraints"):
        if section in b:
            part = check_object(b[section], p[section], section)
            for key, value in part.items():
                rule = p[section]["properties"][key]
                if "enum" in rule and value not in rule["enum"]:
                    raise BriefError("invalid " + section + "." + key)
                if rule.get("type") == "string" and not isinstance(value, str):
                    raise BriefError("invalid text " + section + "." + key)
                if rule.get("type") == "array" and (not isinstance(value, list) or not all(isinstance(x, str) for x in value)):
                    raise BriefError("invalid list " + section + "." + key)
    out = check_object(b["deliverable"], p["deliverable"], "deliverable")
    if out["format"] != "pc1x_sound_recipe" or out["installability"] != "research_only":
        raise BriefError("No installed/verified Program claims allowed")
    if any(key in out and (not isinstance(out[key], list) or not all(isinstance(x, str) for x in out[key]))
           for key in ("evidence_refs", "limitations")):
        raise BriefError("invalid deliverable metadata")
    if matrix["general_android_write_allowlist"]:
        raise BriefError("new nonempty allowlist requires independent review")
    family = chars.get("family", "unknown")
    if family not in CONTROL_GROUPS:
        raise BriefError("invalid family")
    return {
        "schema_version": "0.1",
        "target_instrument": "Kurzweil PC1X internal sound engine",
        "requested_sound": b["request_text"],
        "reference": ref,
        "reference_audio_analyzed_by_planner": False,
        "family": family,
        "timbral_goals": chars,
        "performance_goals": b.get("performance", {}),
        "candidate_control_groups_only": CONTROL_GROUPS[family],
        "chosen_factory_program": None,
        "parameter_edits": [],
        "installability": "research_only",
        "sysex_generated": False,
        "midi_out_authorized": False,
        "hardware_audio_verified": False,
        "limitations": [
            "No PC1X internal engine parameter mappings are authorized for general editing",
            "No physical Program, audio matching, or OS compatibility has been verified"
        ]
    }

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("brief", type=Path)
    args = cli.parse_args()
    print(json.dumps(plan(load(args.brief)), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
