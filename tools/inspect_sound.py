#!/usr/bin/env python3
"""Read-only PC1X layer profile and comparison of existing local Programs."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.inspect_pc1x_program_layers import COMMON, STRIDE
from tools.pc1x_discovery import engine, preset_alignment
from tools import sound_inspection_extended as extension
from tools.modulation_reference import evaluate_lfo, observe_fun_operation

ATLAS = ROOT / "schemas/pc1x-layer-field-atlas-v0.14.json"
OS101_EVIDENCE = ROOT / "evidence/pc1x-next-os101-solar-lead.json"
VERSION = "pc1x-sound-inspection/1"
UNKNOWN = "UNKNOWN"
PHASE = "lfo1_phase_candidate"
SHAPE = "lfo1_shape_candidate"
FUNCTION = "fun1_function_candidate"
INPUT_A = "fun1_input_a_candidate"
INPUT_B = "fun1_input_b_candidate"
FILTER = "filter_coarse_candidate_unverified"
LABELS = {
    PHASE: "LFO1 Phase", SHAPE: "LFO1 Shape", FUNCTION: "FUN1 Function",
    INPUT_A: "FUN1 Input A", INPUT_B: "FUN1 Input B", FILTER: "Filter Coarse candidate",
}
NATIVE_FIELDS = {
    0x14: (8, {PHASE: 5, SHAPE: 6}),
    0x18: (4, {FUNCTION: 1, INPUT_A: 2, INPUT_B: 3}),
}
EXPANDED_START = {0x14: 46, 0x18: 38}
FORM1 = "observed_form1_expanded_290_232"
FACTORY = "pinned_pc1_os202_primary_compact"
FACTORY_101 = "pinned_pc1_os101_primary_compact"
FACTORY_101_SHA256 = "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630"
PC1X = "Kurzweil PC1X"


def bounded_read(path, limit):
    with path.open("rb") as file:
        data = file.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"{path.name}: input exceeds the supported size")
    return data


def catalog_fields(extended=False):
    fields = {field["id"]: field for field in engine.strict_load(ATLAS)["fields"]}
    result = {field_id: fields[field_id] for field_id in LABELS if field_id in fields}
    if set(result) != set(LABELS) or any(row["width_bytes"] != 1 for row in result.values()):
        raise ValueError("inspector field definitions disagree with the v0.14 catalog")
    if extended:
        extension.catalog_check(fields)
    return result


def unknown(reason):
    return {"status": "unknown", "reason": reason}


def known(value, evidence):
    return {"status": "known", "value": value, "evidence": evidence}


def frame_context(digest):
    evidence = engine.strict_load(OS101_EVIDENCE)
    attested = {evidence["backup"]["sha256"]}
    attested.update(row["returned_sysex_sha256"] for row in evidence["single_byte_experiments"])
    if digest in attested:
        return PC1X, "1.01", ["pc1x-next-os101-solar-lead: exact archived frame SHA-256"]
    if digest == preset_alignment.PIANO_SHA256:
        return PC1X, UNKNOWN, ["PC1X-067: archived PC1X capture; OS unassigned"]
    return UNKNOWN, UNKNOWN, ["validated Form 1 envelope; no matching device attestation"]


def expanded_layers(body, catalog, *, extended=False):
    count, remainder = divmod(len(body) - COMMON, STRIDE)
    if remainder or not 1 <= count <= 4:
        raise ValueError("invalid observed expanded layer count")
    for start in range(COMMON, len(body), STRIDE):
        layer = body[start:start + STRIDE]
        raw = {}
        for tag, (_, fields) in NATIVE_FIELDS.items():
            if layer[EXPANDED_START[tag]] == tag:
                raw.update((field, layer[catalog[field]["relative_offset"]]) for field in fields)
        if extended:
            raw.update(extension.raw_fields(extension.expanded_blocks(layer)))
        elif tuple(layer[182:230:16]) == tuple(preset_alignment.MARKERS):
            raw[FILTER] = layer[catalog[FILTER]["relative_offset"]]
        yield raw


def compact_layers(record, sizes, *, extended=False):
    from tools.pc1x_discovery.pc1x_rom_loader import walk_program_tags

    tags, terminator = walk_program_tags(record, 4 + int.from_bytes(record[4:6], "big"), sizes)
    if terminator is None or len(record) - terminator not in (1, 2):
        raise ValueError("invalid compact Program tag chain")
    starts = [pos for pos, tag in tags if tag == 9]
    if not 1 <= len(starts) <= 4:
        raise ValueError("invalid compact layer count")
    for begin, end in zip(starts, (*starts[1:], terminator), strict=True):
        raw = {}
        sections = [(pos, tag) for pos, tag in tags if begin <= pos < end]
        for pos, tag in sections:
            if tag in NATIVE_FIELDS:
                length, fields = NATIVE_FIELDS[tag]
                if sizes[tag] != length or pos + length > end or raw.keys() & fields.keys():
                    raise ValueError("ambiguous compact modulation segment")
                raw.update((field, record[pos + relative]) for field, relative in fields.items())
        if extended:
            raw.update(extension.raw_fields(extension.compact_blocks(record, end, sections, sizes)))
        yield raw


def compiler_values(name, number, raw, input_format):
    lfo = unknown("compiler prediction requires a verified OS 2.02 Program, layer and Shape/Phase case")
    fun = unknown("compiler prediction requires a verified OS 2.02 FUN1 block")
    operation = unknown("structural operation requires a PC1X-139 Function code and context")
    if input_format != FACTORY or number != 1:
        return lfo, fun, operation

    phase, shape = raw.get(PHASE), raw.get(SHAPE)
    context = {
        "instrument": PC1X,
        "os_version": "2.02",
        "program": name,
        "program_format": input_format,
        "layer": number,
    }
    if type(phase) is int and phase in range(4) and type(shape) is int:
        phase_word = phase << 14
        prediction = evaluate_lfo(context, phase_word, shape)
        if prediction["compilation"]["status"] == "observed_context_match":
            lfo = known(
                {"phase_word": phase_word,
                 "initial_word": prediction["compilation"]["initial_word"]},
                ["PC1X-128", "C-PC1X-071"],
            )
    if name in ("Solar Lead", "Classic E Piano", "Piano & Strings") and all(
        field in raw for field in (FUNCTION, INPUT_A, INPUT_B)
    ):
        fun = known({"directory_selector": raw[FUNCTION], "input_a_word": raw[INPUT_A] << 3,
                     "input_b_word": raw[INPUT_B] << 3}, ["PC1X-133", "C-PC1X-073"])
    fun_operation = observe_fun_operation(context, raw.get(FUNCTION))
    if fun_operation["status"] == "observed_structural_operation":
        operation = known(
            fun_operation["operation"],
            ["PC1X-139: static instruction forms"],
        )
    return lfo, fun, operation


def evidence_needed(field):
    if field in (PHASE, SHAPE):
        subject = "LFO consumer and control effect in the same layer and OS"
    elif field in (FUNCTION, INPUT_A, INPUT_B):
        subject = "operand and result provenance in this FUN1 instance"
    else:
        subject = "filter consumer, scale and control effect in this algorithm"
    return f"Verify {subject}, then a scoped write/readback and rollback."


def layer_profile(name, number, values, input_format):
    lfo, fun, operation = compiler_values(name, number, values, input_format)
    basis = "native tag geometry" if input_format in (FACTORY, FACTORY_101) else "observed expanded tag or DSP geometry"
    return {
        "layer": number,
        "fields": {
            field: {
                "label": label,
                "raw": known(values[field], [basis]) if field in values
                       else unknown("field absent or its geometry is not verified in this layer"),
                "interpretation": unknown("PC1X control meaning and units are not verified here"),
            }
            for field, label in LABELS.items()
        },
        "predictions": {"lfo1_compiler_initial": lfo, "fun1_compiler_selectors": fun},
        "observations": {"fun1_target_instruction": operation},
    }


def extend_layer(layer, values, catalog, model, os_version, input_format, *, include_envelopes=False):
    factory = input_format in (FACTORY, FACTORY_101)
    field_definitions = extension.FIELDS if include_envelopes else extension.V2_FIELDS
    envelope_field_ids = extension.ENVELOPE_FIELD_IDS if include_envelopes else frozenset()
    origins = {
        field: (f"bounded compact tag 0x{tag:02X} +{offset}, 1 byte" if factory else
                f"observed Form 1 layer +{catalog[field]['relative_offset']}, 1 byte")
        for tag, (_, fields) in NATIVE_FIELDS.items() for field, offset in fields.items()
    }
    for field_id, field in field_definitions.items():
        coordinate = extension.origin(field, factory)
        origins[field_id] = coordinate
        layer["fields"][field_id] = {
            "label": field.label,
            "raw": (known(values[field_id], [coordinate]) if field_id in values else
                    unknown("required bounded tag or layer layout is absent or ambiguous")),
            "interpretation": unknown("PC1X consumer, musical meaning and units are unverified"),
        }
    context = {"model": model, "os": os_version, "format": input_format, "layer": layer["layer"]}
    for field_id, row in layer["fields"].items():
        present = row["raw"]["status"] == "known"
        references = extension.field_references(field_id, factory, present)
        if input_format == FACTORY_101:
            if field_id in envelope_field_ids:
                field = field_definitions[field_id]
                if field.tag == 0x20:
                    references = [{
                        "class": "raw", "source": "PC1X-140 / PC1X-163 / PC1X-166",
                        "scope": "Raw tag 0x20 coordinate transferred through byte-identical pinned Primary records; OS 1.01 tag-0x20 dispatch, ENVCTRL semantics and coefficient meaning remain unverified.",
                    }]
                else:
                    references = [{
                        "class": "raw", "source": "PC1X-115 / PC1X-153 / PC1X-163 / PC1X-166",
                        "scope": "Raw tag 0x21 coordinate structurally anchored and transferred through byte-identical pinned Primary records; OS 1.01 timing meaning, runtime behavior and writability remain unverified.",
                    }]
            else:
                references = [{"class": "raw", "source": "PC1X-160",
                               "scope": "OS 1.01 factory structural extraction; runtime interpretation unverified."}]
        row.update(
            origin=origins[field_id], context=context,
            evidence_class="raw" if present else "unproven",
            references=references,
            editing_domain=unknown("legal PC1X values for editing are not established"),
            evidence_needed=(extension.editing_evidence(field_id) if field_id in field_definitions else
                             evidence_needed(field_id)),
        )


def profile(path, factory_name, provenance, catalog, *, extended=False):
    if factory_name is None:
        raw = bounded_read(path, 1500)
        digest = sha256(raw).hexdigest()
        name, body = engine.decode_observed_program(
            raw, allow_attested_selector=digest == preset_alignment.PIANO_SHA256
        )
        model, os_version, source = frame_context(digest)
        input_format = FORM1
        decoded = expanded_layers(body, catalog, extended=extended)
    else:
        from tools.pc1x_discovery.frq_firmware_anchor import PC1_SHA
        from tools.pc1x_discovery.pc1x_memory_edges import verify_provenance

        image = bounded_read(path, 31 * preset_alignment.BLOCK_SIZE)
        digest = sha256(image).hexdigest()
        if digest not in (PC1_SHA, FACTORY_101_SHA256):
            raise ValueError("factory mode requires the pinned decoded PC1 OS 2.02 image or OS 1.01 image")
        details = verify_provenance(bounded_read(provenance, 400_000))["details"]["native_loader"]
        sizes = {int(tag): width for tag, width in details["initialized_tag_sizes"].items()}
        records = preset_alignment.primary_records(image)
        key = factory_name.encode("ascii")
        if key not in records:
            raise ValueError(f"Program not present in the pinned Primary bank: {factory_name}")
        name = factory_name
        if digest == FACTORY_101_SHA256:
            model, os_version = PC1X, "1.01"
            source = ["PC1X-160: pinned OS 1.01 image; compact grammar compared with PC1X-064"]
            input_format = FACTORY_101
        else:
            model, os_version, source = PC1X, "2.02", ["PC1X-067: pinned decoded PC1 image and PC1X-064 loader map"]
            input_format = FACTORY
        decoded = compact_layers(records[key], sizes, extended=extended)

    layers = []
    for number, values in enumerate(decoded, 1):
        layer = layer_profile(name, number, values, input_format)
        if extended:
            extend_layer(layer, values, catalog, model, os_version, input_format, include_envelopes=True)
        layers.append(layer)
    return {
        "program": name, "model": model, "os": os_version, "format": input_format,
        "input_sha256": digest, "provenance": source,
        "layers": layers,
    }


def compare(left, right, *, extended=False):
    rows = []
    left_layers = {layer["layer"]: layer for layer in left["layers"]}
    right_layers = {layer["layer"]: layer for layer in right["layers"]}
    compatible = all(left[key] == right[key] for key in ("format", "model", "os"))
    fields = dict.fromkeys((*LABELS, *extension.FIELDS) if extended else LABELS)
    for number in sorted(left_layers.keys() | right_layers.keys()):
        left_fields = left_layers.get(number, {}).get("fields", {})
        right_fields = right_layers.get(number, {}).get("fields", {})
        for field in fields:
            a = left_fields.get(field, {}).get("raw", unknown("layer absent on the left"))
            b = right_fields.get(field, {}).get("raw", unknown("layer absent on the right"))
            if not compatible:
                status, reason = "not_comparable", "different format, model or OS context"
            elif a["status"] != "known" or b["status"] != "known":
                status, reason = "not_comparable", "layer or anchored field missing"
            else:
                status = "equal" if a["value"] == b["value"] else "different"
                reason = "raw values in the same layout context"
            needed = (extension.editing_evidence(field) if extended and field in extension.FIELDS else
                      evidence_needed(field))
            row = {"layer": number, "id": field, "left": a, "right": b,
                   "status": status, "reason": reason, "evidence_needed": needed}
            if extended:
                row.update(basis="raw", semantic=unknown("PC1X musical equivalence is unverified"))
            rows.append(row)
    return rows


def print_profile(data):
    print(f'{data["program"]} | {data["model"]} | OS {data["os"]} | {data["format"]}')
    for layer in data["layers"]:
        fields = []
        for row in layer["fields"].values():
            raw = row["raw"]
            value = raw["value"] if raw["status"] == "known" else f'{UNKNOWN} ({raw["reason"]})'
            fields.append(f'{row["label"]}={value}')
        print(f'  Layer {layer["layer"]}  {", ".join(fields)}')
        for label, item in (*layer["predictions"].items(), *layer["observations"].items()):
            if item["status"] == "known":
                print(f'    {label}  {item["value"]}')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path, help="Local Form 1 .syx, or the pinned decoded image in factory mode")
    parser.add_argument("--factory", metavar="NAME", help="Inspect a Primary Program from a pinned PC1 OS 1.01 or 2.02 image")
    parser.add_argument("--provenance", type=Path, help="Pinned PC1X-064 provenance JSON, required in factory mode")
    parser.add_argument("--compare", type=Path, help="Optional second local input")
    parser.add_argument("--compare-factory", metavar="NAME", help="Select a named Primary Program for the second input")
    parser.add_argument("--json", action="store_true", help="Print the versioned machine-readable profile and diff")
    parser.add_argument("--extended", action="store_true",
                        help="Inspect extended raw fields including envelope candidates (report v3)")
    args = parser.parse_args(argv)
    if args.compare_factory is not None and args.compare is None:
        parser.error("--compare-factory requires --compare")
    if (args.factory is not None or args.compare_factory is not None) and args.provenance is None:
        parser.error("factory mode requires --provenance")
    try:
        catalog = catalog_fields(args.extended)
        left = profile(args.program, args.factory, args.provenance, catalog, extended=args.extended)
        right = (profile(args.compare, args.compare_factory, args.provenance, catalog, extended=args.extended)
                 if args.compare is not None else None)
        document = {"schema_version": extension.VERSION if args.extended else VERSION,
                    "editing_authorized": False, "program": left, "comparison": None}
        if right is not None:
            document["comparison"] = {"program": right, "fields": compare(left, right, extended=args.extended)}
    except (OSError, ValueError, ImportError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(document, indent=2, ensure_ascii=True))
    else:
        print("Read-only inspection. Editing is not authorized.")
        if args.extended:
            print("Extended report v3. PC1X sound meaning is UNKNOWN. --json includes provenance and raw references.")
        print_profile(left)
        if right is not None:
            print_profile(right)
            for row in document["comparison"]["fields"]:
                a, b = row["left"].get("value", UNKNOWN), row["right"].get("value", UNKNOWN)
                detail = f'{a} -> {b} ({row["reason"]})'
                if row["status"] != "equal":
                    detail += f'. Evidence needed: {row["evidence_needed"]}'
                field_id = row["id"]
                label = (extension.FIELDS[field_id].label if args.extended and field_id in extension.FIELDS
                         else LABELS[field_id])
                print(f'  Layer {row["layer"]} {label} {row["status"]}  {detail}')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
