"""Read-only PC1X update probing and scoped semantic evidence validation."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
from .local_output import new_output, write_json

from .engine import require_keys, strict_load
from tools.match_pc1x_pc2_fingerprints import inspect_pc1x
from tools.validate_pc1x_next_os101 import decode_reported_form1_frame

VERSION = "pc1x-firmware-evidence/1"
SHA256 = re.compile(r"^[0-9a-f]{64}$")
MARKERS = (0x50, 0x51, 0x52)
OPS = ("sign8", "mask", "add", "multiply")
ARCHIVE_202_SHA256 = "648a2f1271b9d6d41974dd4454877e863d7f554d1b8f730bbaf15d1cc5a539bd"
REFERENCE_101_SHA256 = "44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def layer_fingerprints(body):
    if len(body) not in (522, 754, 986, 1218):
        raise ValueError("unsupported reference geometry")
    layers = [body[i:i + 232] for i in range(290, len(body), 232)]
    if not all(tuple(layer[i] for i in (182, 198, 214)) == MARKERS for layer in layers):
        raise ValueError("reference does not have the expected descriptor markers")
    return {window for layer in layers for i in range(217)
            if len(set(window := layer[i:i + 16])) >= 8 and sum(v != 0 for v in window) >= 10}


def marker_offsets(image, markers):
    a, b, c = (re.escape(bytes([value])) for value in markers)
    pattern = re.compile(a + b"(?=.{15}" + b + b".{15}" + c + b")", re.S)
    return {match.start() for match in pattern.finditer(image)}


def cpu32_links(image, base):
    """Screen opcode-shaped words for one hypothesized flat load address."""
    words = offsets = prologues = 0
    for i in range(0, len(image) - 5, 2):
        if image[i:i+2] not in (b"\x4e\xb9", b"\x4e\xf9"):
            continue
        words += 1
        target = int.from_bytes(image[i+2:i+6], "big") - base
        if target % 2 or not 0 <= target < len(image) - 1:
            continue
        offsets += 1
        if image[target:target+2] in (b"\x4e\x56", b"\x48\xe7"):
            prologues += 1
    return dict(opcode_words=words, aligned_in_image=offsets, prologue_shaped=prologues)


def probe(archive, reference_frame):
    """Compare candidate interpretations with an independent older PC1X object."""
    archive_hash, reference_hash = sha(archive.read_bytes()), sha(reference_frame)
    if (archive_hash, reference_hash) != (ARCHIVE_202_SHA256, REFERENCE_101_SHA256):
        raise ValueError("probe requires the pinned 2.02 update and recorded 1.01 baseline")
    body = decode_reported_form1_frame(reference_frame)["decoded_body"]
    windows = layer_fingerprints(body)
    controls = [order for order in itertools.permutations(MARKERS) if order != MARKERS]
    results = {}
    for codec, image in inspect_pc1x(archive).items():
        matches = marker_offsets(image, MARKERS)
        results[codec] = dict(
            decoded_bytes=len(image),
            fingerprint_matches=sum(window in image for window in windows),
            ordered_marker_hits=len(matches),
            repeated_at_layer_stride=sum(i+232 in matches for i in matches),
            permuted_marker_hits=[len(marker_offsets(image, order)) for order in controls],
            cpu32=cpu32_links(image, 65536),
        )
    return dict(schema_version="pc1x-firmware-probe/1", firmware_version="2.02", firmware_sha256=archive_hash,
                reference_version="1.01", reference_sha256=reference_hash, reference_windows=len(windows),
                results=results, writable_fields=0)


def transform(encoded, operations):
    value = encoded
    for operation in operations:
        require_keys(operation, ("op", "operand"), "operation")
        op, operand = operation["op"], operation["operand"]
        if op not in OPS or type(operand) is not int:
            raise ValueError("unsupported operation")
        if op == "sign8":
            if operand != 0 or not 0 <= value <= 255:
                raise ValueError("sign8 requires an unextended byte and operand zero")
            value -= 256 if value >= 128 else 0
        elif op == "mask":
            if not 0 <= operand <= 255:
                raise ValueError("unexpected mask width")
            value &= operand
        elif op == "add":
            value += operand
        else:
            value *= operand
    return value


def evaluate(inventory, traces, observations):
    """Score observational fits and identify annotated sites within the stated image."""
    require_keys(inventory, ("version", "sha256", "verified_code", "bytes"), "image inventory")
    if not isinstance(inventory["version"], str) or not SHA256.fullmatch(inventory["sha256"]):
        raise ValueError("invalid firmware identity")
    size = inventory["bytes"]
    if type(size) is not int or size < 1:
        raise ValueError("invalid firmware size")
    spans = inventory["verified_code"]
    if any(type(a) is not int or type(b) is not int or not 0 <= a < b <= size for a, b in spans):
        raise ValueError("invalid code span")
    ids, cards = set(), []
    for trace in traces:
        require_keys(trace, ("id", "parameter", "version", "image_sha256", "scope", "layout", "context",
                             "offset", "sites", "operations", "alternative"), "trace")
        ident = trace["id"]
        if ident in ids:
            raise ValueError("duplicate trace ID")
        ids.add(ident)
        if trace["scope"] not in ("common", "layer") or type(trace["offset"]) is not int or trace["offset"] < 0:
            raise ValueError("invalid field scope")
        sites = trace["sites"]
        require_keys(sites, ("entry", "load", "transform", "sink"), "trace sites")
        # An isolated opcode match or an analyst's data-region note cannot
        # establish a code path from an object access to an interpreter.
        chain = tuple(sites.values())
        identity = (trace["version"], trace["image_sha256"]) == (inventory["version"], inventory["sha256"])
        site_match = (identity and all(type(x) is int and any(a <= x < b for a, b in spans) for x in chain)
                      and len(set(chain)) == 4)
        candidate = trace["parameter"]
        scores = dict(support=0, contradictions=0, duplicates=0, incompatible=0, support_groups=0)
        compared = {}
        expected_source = ("SYNTHETIC_INDEPENDENT" if inventory["version"].startswith("synthetic/")
                           else "PC1X_INDEPENDENT")
        for row in observations:
            require_keys(row, ("parameter", "version", "scope", "layout", "context", "group", "fingerprint",
                               "encoded", "display", "source"), "observation")
            labels = ("parameter", "version", "scope", "layout", "context")
            if not identity or row["source"] != expected_source or any(
                    row[k] != trace[k] for k in labels):
                if row["parameter"] == candidate:
                    scores["incompatible"] += 1
                continue
            fingerprint = row["fingerprint"]
            if not SHA256.fullmatch(fingerprint) or type(row["encoded"]) is not int or not 0 <= row["encoded"] <= 255:
                raise ValueError("invalid observation identity or field")
            if type(row["display"]) is not int:
                raise ValueError("observation must have explicit integer semantics")
            point = row["encoded"], row["display"]
            if fingerprint in compared:
                previous_point, aliases = compared[fingerprint]
                if previous_point != point:
                    raise ValueError("same capture has conflicting annotations")
                scores["duplicates"] += 1
                aliases.add(row["group"])
            else:
                compared[fingerprint] = point, {row["group"]}
        groups = set()
        codes = set()
        for (encoded, display), aliases in compared.values():
            predicted = transform(encoded, trace["operations"])
            scores["support" if predicted == display else "contradictions"] += 1
            if predicted == display and len(aliases) == 1:
                groups.update(aliases)
                codes.add(encoded)
        scores["support_groups"] = len(groups)
        fit = ("incompatible_image" if not identity else "contradicted" if scores["contradictions"] else
               "matched_observations" if len(groups) >= 2 and len(codes) >= 2 else "insufficient_observations")
        missing = ["verified control-flow edges and value provenance from load to sink"]
        if not identity:
            missing.append("matching version and image hash")
        elif fit == "insufficient_observations":
            missing.append("two independent capture groups and distinct input codes")
        elif fit == "contradicted":
            missing.append("explanation for incompatible values")
        cards.append(dict(trace=trace, scores=scores, confidence="unanchored" if identity else "incompatible_image",
                          site_evidence="sites_in_verified_spans" if site_match else "unverified_sites",
                          static_provenance_verified=False, observational_fit=fit, missing_evidence=missing))
    admitted = {}
    for card in cards:
        if card["observational_fit"] != "matched_observations":
            continue
        trace = card["trace"]
        key = tuple(trace[k] for k in ("parameter", "version", "scope", "layout", "context"))
        admitted.setdefault(key, []).append(card)
    for competing in admitted.values():
        if len({(card["trace"]["offset"], json.dumps(card["trace"]["operations"], sort_keys=True)) for card in competing}) > 1:
            for card in competing:
                card["observational_fit"] = "ambiguous"
                card["missing_evidence"].append("independent observation discriminating competing traces")
    return dict(schema_version=VERSION, storage="local_only", source=inventory,
                evidence=sorted(cards, key=lambda card: card["trace"]["id"]), writable_fields=0)


def summarize(report):
    states = ("incompatible_image", "unanchored", "contradicted", "supported", "ambiguous", "insufficient_observations")
    fits = ("incompatible_image", "contradicted", "matched_observations", "ambiguous", "insufficient_observations")
    return dict(schema_version="pc1x-firmware-evidence-summary/1", writable_fields=0,
                counts={s: sum(c["confidence"] == s for c in report["evidence"]) for s in states},
                verified_firmware_paths=0,
                observational_fit_counts={s: sum(c["observational_fit"] == s for c in report["evidence"]) for s in fits})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("probe", help="probe candidate update decodings and an archived reference capture")
    search.add_argument("archive", type=Path)
    search.add_argument("reference_frame", type=Path)
    validate = commands.add_parser("validate", help="score locally annotated trace candidates")
    validate.add_argument("input", type=Path)
    validate.add_argument("image", type=Path, help="local image corresponding to the trace inventory")
    validate.add_argument("output", type=Path)
    validate.add_argument("--public-summary", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "probe":
            print(json.dumps(probe(args.archive, args.reference_frame.read_bytes()), indent=2, sort_keys=True))
            return
        protected = (args.input, args.image)
        new_output(args.output, private=not args.public_summary, inputs=protected)
        data = strict_load(args.input)
        require_keys(data, ("inventory", "traces", "observations"), "trace bundle")
        image = args.image.read_bytes()
        if len(image) != data["inventory"]["bytes"] or sha(image) != data["inventory"]["sha256"]:
            raise ValueError("image hash or size mismatch")
        report = evaluate(**data)
        write_json(args.output, summarize(report) if args.public_summary else report,
                   private=not args.public_summary, inputs=protected)
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
