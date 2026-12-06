"""Read-only differential analysis; no serializer, MIDI or capability promotion."""
import hashlib
import json
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
from tools.validate_pc1x_next_os101 import decode_reported_form1_frame

SOURCES = {"PC2_GUI", "PC1X_READBACK", "PC1X_AUDIO", "SYNTHETIC"}
SIZES = {522, 754, 986, 1218}
HEX = re.compile(r"^[0-9a-f]{64}$")


def strict_load(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate key: {key}")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError(f"Invalid JSON number: {value}")
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def require_keys(obj, required, label):
    if not isinstance(obj, dict) or set(obj) != set(required):
        raise ValueError(f"{label}: missing or unsupported fields")


def decode_observed_program(raw, *, allow_attested_selector=False):
    """Decode Form 1. Relax the selector only after verifying a known frame digest."""
    if (len(raw) < 17 or raw[:7] != bytes.fromhex("F0 07 00 78 09 01 0A")
            or raw[-1] != 0xF7 or (not allow_attested_selector and raw[7:9] != b"\x01\x02")):
        raise ValueError("sample: invalid observed Program frame")
    if any(byte >= 128 for byte in raw[1:-1]):
        raise ValueError("sample: invalid MIDI data byte")
    size = (raw[9] << 14) | (raw[10] << 7) | raw[11]
    if size not in SIZES:
        raise ValueError("sample: unsupported body size")
    try:
        end = raw.index(0, 13, -2)
    except ValueError as exc:
        raise ValueError("sample: missing Program name") from exc
    if end == 13 or any(c < 32 or c > 126 for c in raw[13:end]) or raw[end + 1] != 1:
        raise ValueError("sample: invalid name or form")
    parsed = decode_reported_form1_frame(raw, size)
    if parsed["prefix_bytes"] != end + 2 or parsed["trailing_value"] != 0:
        raise ValueError("sample: invalid packing or padding")
    return raw[13:end].decode("ascii"), parsed["decoded_body"]


def sample(spec, directory):
    require_keys(spec, ("path", "sha256", "codec", "bytes", "body_bytes", "program", "slot",
                        "os", "layer", "algorithm", "timestamp"), "sample")
    if (not isinstance(spec["path"], str) or not spec["path"] or
            not isinstance(spec["sha256"], str) or not HEX.fullmatch(spec["sha256"]) or
            type(spec["bytes"]) is not int or not 0 < spec["bytes"] <= 1600 or
            type(spec["body_bytes"]) is not int or not 0 < spec["body_bytes"] <= 1218):
        raise ValueError("sample: invalid path, hash or size")
    for field in ("program", "slot", "os", "algorithm"):
        if not isinstance(spec[field], str) or not spec[field].strip():
            raise ValueError(f"sample: missing {field}; use UNKNOWN")
    if type(spec["layer"]) is not int or not 0 <= spec["layer"] <= 3:
        raise ValueError("sample: layer must be zero-based 0..3")
    if spec["timestamp"] is not None and (not isinstance(spec["timestamp"], str) or not spec["timestamp"].strip()):
        raise ValueError("sample: timestamp must be a string or null")
    raw = (directory / spec["path"]).read_bytes()
    if len(raw) != spec["bytes"] or hashlib.sha256(raw).hexdigest() != spec["sha256"]:
        raise ValueError("sample: hash or size mismatch")
    if spec["codec"] == "decoded_body":
        body = raw
    elif spec["codec"] == "pc1x_observed_form1":
        program, body = decode_observed_program(raw)
        if spec["program"] != "UNKNOWN" and program != spec["program"]:
            raise ValueError("sample: Program name does not match frame")
    else:
        raise ValueError("sample: unsupported codec")
    if len(body) != spec["body_bytes"]:
        raise ValueError("sample: body length mismatch")
    return body


def next_experiments(hypotheses):
    preflight = "Reuse retained local captures and verify baseline hashes and isolation before comparison."
    proposals = []
    cases = (
        (lambda h: h["support"] and h["counterexamples"],
         "Compare the original control values and actions for the supporting and opposing pairs.",
         "A repeatable split by initial value distinguishes a conditional change from an inconsistent correlation."),
        (lambda h: not h["support"] and h["uncertain"],
         "Review the retained pairs for missing context or isolate the change using existing records.",
         "An eligible pair can show whether the offset follows the isolated action."),
        (lambda h: len(h["support"]) == 1 and not h["counterexamples"],
         "Look for a second independent pair with the same action and context.",
         "A consistent change supports replication; an eligible unchanged offset is a counterexample."),
    )
    for matches, proposal, discriminates in cases:
        target = next((h for h in hypotheses if matches(h)), None)
        if target is not None:
            proposals.append({
                "priority": len(proposals) + 1,
                "proposal": f"{target['source']} offset {target['offset']} ({target['body_bytes']} bytes). {proposal}",
                "discriminates": discriminates,
                "preflight": preflight,
            })
        if len(proposals) == 2:
            break
    if not hypotheses:
        proposals.append({
            "priority": 1,
            "proposal": "Find a retained pair with a documented isolated change. No changed offsets were observed.",
            "discriminates": "A changed body distinguishes a persisted edit from a no-change comparison.",
            "preflight": preflight,
        })
    return proposals


def analyze(manifest, directory):
    require_keys(manifest, ("schema_version", "experiments"), "manifest")
    if manifest["schema_version"] != "pc1x-discovery-experiments/1":
        raise ValueError("unsupported manifest version")
    if not isinstance(manifest["experiments"], list) or not manifest["experiments"]:
        raise ValueError("manifest: experiments required")
    reports, identifiers = [], set()
    for experiment in manifest["experiments"]:
        require_keys(experiment, ("id", "source", "action", "layout", "confounders", "before", "after"), "experiment")
        ident = experiment["id"]
        if not isinstance(ident, str) or not ident or ident in identifiers:
            raise ValueError("duplicate or missing experiment id")
        identifiers.add(ident)
        if experiment["source"] not in SOURCES or not isinstance(experiment["action"], str) or not experiment["action"].strip():
            raise ValueError(f"{ident}: invalid source or action")
        if experiment["layout"] not in ("UNKNOWN", "pc1x_observed_290_232"):
            raise ValueError(f"{ident}: invalid layout")
        if experiment["source"] == "PC2_GUI" and experiment["layout"] != "UNKNOWN":
            raise ValueError(f"{ident}: PC2 GUI evidence requires absolute offsets")
        if not isinstance(experiment["confounders"], list) or any(not isinstance(c, str) or not c.strip() for c in experiment["confounders"]):
            raise ValueError(f"{ident}: invalid confounders")
        before_spec, after_spec = experiment["before"], experiment["after"]
        before, after = sample(before_spec, directory), sample(after_spec, directory)
        if len(before) != len(after):
            raise ValueError(f"{ident}: incompatible decoded lengths")
        if experiment["layout"] == "pc1x_observed_290_232" and len(before) not in SIZES:
            raise ValueError(f"{ident}: unsupported observed layout size")
        if experiment["layout"] == "pc1x_observed_290_232":
            layer_count = (len(before) - 290) // 232
            if any(spec["layer"] >= layer_count for spec in (before_spec, after_spec)):
                raise ValueError(f"{ident}: declared layer outside decoded body")
        confounders = list(experiment["confounders"])
        pc2_absolute_only = (experiment["source"] == "PC2_GUI"
                             and before_spec["codec"] == after_spec["codec"] == "decoded_body")
        if experiment["layout"] == "UNKNOWN" and not pc2_absolute_only:
            confounders.append("layout_unknown")
        for key in ("program", "slot", "os", "layer", "algorithm"):
            if before_spec[key] != after_spec[key]:
                confounders.append(f"{key}_changed")
            if before_spec[key] == "UNKNOWN" or after_spec[key] == "UNKNOWN":
                confounders.append(f"{key}_unknown")
        changes = []
        for offset, (a, b) in enumerate(zip(before, after)):
            if a == b:
                continue
            row = {"offset": offset, "xor_mask": f"{a ^ b:02X}", "region": "unclassified",
                   "layer_index": None, "layer_relative_offset": None}
            if experiment["layout"] == "pc1x_observed_290_232":
                if offset < 290:
                    row["region"] = "common_candidate"
                else:
                    row.update(region="layer_candidate", layer_index=(offset - 290) // 232,
                               layer_relative_offset=(offset - 290) % 232)
            changes.append(row)
        if any(c["region"] == "layer_candidate" and c["layer_index"] != before_spec["layer"] for c in changes):
            confounders.append("cross_layer_change")
        intervals = []
        for change in changes:
            offset = change["offset"]
            if intervals and offset == intervals[-1]["end"] + 1:
                intervals[-1]["end"] = offset
            else:
                intervals.append({"start": offset, "end": offset})
        multi_byte = []
        reports.append({"id": ident, "source": experiment["source"], "action": experiment["action"],
                        "before_sha256": before_spec["sha256"], "after_sha256": after_spec["sha256"],
                        "before_metadata": {k: before_spec[k] for k in ("codec", "bytes", "body_bytes", "timestamp")},
                        "after_metadata": {k: after_spec[k] for k in ("codec", "bytes", "body_bytes", "timestamp")},
                        "context": {k: before_spec[k] for k in ("program", "slot", "os", "layer", "algorithm")},
                        "after_context": {k: after_spec[k] for k in ("program", "slot", "os", "layer", "algorithm")},
                        "provenance": "unverified_input_claim",
                        "layout": experiment["layout"], "changes": changes, "intervals": intervals,
                        "confounders": sorted(set(confounders)),
                        "multi_offset": len(changes) > 1,
                        "contiguous_multibyte_hypothesis": any(i["end"] > i["start"] for i in intervals),
                        "synthetic_multibyte_hypotheses": multi_byte,
                        "bitfield_hypothesis": any(int(c["xor_mask"], 16).bit_count() == 1 for c in changes),
                        "writable": False})
    reports.sort(key=lambda row: row["id"])
    atlas = strict_load(TOOLS.parent / "schemas" / "pc1x-layer-field-atlas-v0.14.json")
    hypotheses = []
    groups = {}
    for item in reports:
        key = (item["source"], item["action"], item["layout"],
               item["before_metadata"]["body_bytes"],
               tuple(item["context"].items()), tuple(item["after_context"].items()))
        groups.setdefault(key, []).append(item)
    for key, experiments in sorted(groups.items()):
        source, _, _, body_bytes, _, _ = key
        comparable = [item for item in experiments if not item["confounders"]]
        uncertain = [item["id"] for item in experiments if item["confounders"]]
        other_context = [item["id"] for item in reports if item not in experiments]
        offsets = sorted({change["offset"] for item in experiments for change in item["changes"]})
        for offset in offsets:
            support = [item["id"] for item in experiments if any(c["offset"] == offset for c in item["changes"])]
            reference = next(item for item in experiments if item["id"] == support[0])
            counter = [item["id"] for item in comparable if not any(c["offset"] == offset for c in item["changes"])]
            comparable_support = [item["id"] for item in comparable if any(c["offset"] == offset for c in item["changes"])]
            masks = sorted({change["xor_mask"] for item in comparable for change in item["changes"]
                            if change["offset"] == offset})
            cochanged = sorted({change["offset"] for item in comparable if item["id"] in comparable_support
                                for change in item["changes"] if change["offset"] != offset})
            reference_change = next(c for c in reference["changes"] if c["offset"] == offset)
            relative = reference_change["layer_relative_offset"]
            candidates = sorted(field["id"] for field in atlas["fields"]
                                if relative is not None
                                and type(field.get("relative_offset")) is int
                                and type(field.get("width_bytes")) is int
                                and field["relative_offset"] <= relative < field["relative_offset"] + field["width_bytes"])
            hypotheses.append({"source": source, "offset": offset, "body_bytes": body_bytes,
                               "support": comparable_support, "counterexamples": counter,
                               "non_comparable": other_context, "uncertain": uncertain,
                               "action": reference["action"], "layout": reference["layout"],
                               "context": reference["context"], "after_context": reference["after_context"],
                               "observed_xor_masks": masks, "cochanged_offsets": cochanged,
                               "synthetic_value_pairs": [],
                               "confidence": "unverified_correlation", "reason": "Byte co-change only; action and context may differ.",
                               "blockers": ["semantic identity unknown", "no write capability inferred"],
                               "candidate_id": candidates[0] if len(candidates) == 1 else None})
    hypotheses.sort(key=lambda item: (-len(item["support"]), len(item["counterexamples"]), item["source"], item["offset"]))
    return {"schema_version": "pc1x-discovery-report/1", "experiments": reports, "hypotheses": hypotheses,
            "next_experiments": next_experiments(hypotheses),
            "writable_fields": 0, "notice": "Research correlations only; no automatic atlas or allowlist promotion."}
