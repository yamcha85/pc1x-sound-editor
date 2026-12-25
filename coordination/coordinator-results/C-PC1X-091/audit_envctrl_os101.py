"""Bounded, local-only structural comparison for the PC1X OS 1.01 ENVCTRL tag 0x20."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from typing import Iterable


REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.pc1x_discovery import cpu32_trace as cpu
from tools.pc1x_discovery import pc1x_note_on_consumer as note_on


TASK = "C-PC1X-091"
IMAGE_BASE = 0x10000
HANDLER_WINDOW = 256
HANDLER_INSTRUCTION_LIMIT = 80
TRACE_FIELD_LIMIT = 106

PINNED = {
    "os101": {
        "path": "PC1X-153/firmware.bin",
        "sha256": "be39b32e7e38e360c996b271c68ee78a2d690a83a1f698212ef7bb44dc8b7630",
        "bytes": 1_769_472,
    },
    "os202": {
        "path": "PC1X-063/firmware.bin",
        "sha256": "36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725",
        "bytes": 2_031_616,
    },
    "archive202": {
        "path": "PC1X-061/PC1X_COMB202.zip",
        "sha256": "648a2f1271b9d6d41974dd4454877e863d7f554d1b8f730bbaf15d1cc5a539bd",
        "bytes": 1_082_834,
    },
    "provenance": {
        "path": "PC1X-064/object-provenance-final.json",
        "sha256": "58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318",
        "bytes": 327_080,
    },
    "trace202": {
        "path": "PC1X-140/env_native.json",
        "sha256": "ba4b023bf5faf886671efe06e0b52179e58605e065ac1df07093678e8b80d5a4",
        "bytes": 5_653,
    },
    "trace_tool202": {
        "path": "PC1X-140/env_reader.py",
        "sha256": "8ab07968d788ba63ec50761ed10540cb9d1bbed01a5430921a64e27adcecd8c6",
        "bytes": 6_594,
    },
    "anchor_method101": {
        "path": "PC1X-153/verify-anchors.py",
        "sha256": "7e9e03f6193fcbcbbb65982fa5bf09c5ae835e103ee14ea1aa5fe1b0b8adf1f3",
        "bytes": 4_536,
    },
}

ANCHOR_SPECS = (
    ("read3", 3, 48, 15),
    ("read12", 12, 48, 15),
    ("registration", None, 16, 5),
)


class AuditInputError(Exception):
    """A pinned source or prerequisite is unavailable or invalid."""


class AuditStop(Exception):
    """A preregistered structural criterion failed; stop without widening scope."""

    def __init__(self, reason_code: str):
        super().__init__(reason_code)
        self.reason_code = reason_code


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def find_all(haystack: bytes, needle: bytes) -> list[int]:
    """Return all occurrences, including overlapping ones."""
    if not needle:
        raise ValueError("empty search pattern")
    positions: list[int] = []
    start = 0
    while True:
        found = haystack.find(needle, start)
        if found < 0:
            return positions
        positions.append(found)
        start = found + 1


def reverse_word_order(signature: bytes) -> bytes:
    if not signature or len(signature) % 2:
        raise ValueError("signature must contain complete 16-bit words")
    return b"".join(
        signature[index : index + 2]
        for index in range(len(signature) - 2, -1, -2)
    )


def trace_tag_fields(
    rows: Iterable[tuple[int, str, str]],
    handler: int,
    span: int = TRACE_FIELD_LIMIT,
) -> tuple[dict[int, int], dict[int, int]]:
    """Track the bounded A3 cursor and its signed indexed table consumers."""
    ordered = sorted((int(address), mnemonic, operands) for address, mnemonic, operands in rows)
    by_address = {address: (mnemonic, operands) for address, mnemonic, operands in ordered}
    cursor = 1
    last_source: int | None = None
    reads: dict[int, list[int]] = {3: [], 12: []}
    lookups: dict[int, list[int]] = {3: [], 12: []}

    for address, mnemonic, operands in ordered:
        if not handler <= address <= handler + span:
            continue
        if mnemonic == "addq.l" and operands.endswith(", a3"):
            match = re.fullmatch(r"#(-?(?:\d+|\$[0-9a-fA-F]+)), a3", operands)
            if match is None:
                raise AuditStop("CURSOR_STEP_UNRESOLVED")
            value = match.group(1).replace("$", "0x")
            cursor += int(value, 0)
        elif mnemonic == "move.b" and operands == "(a3)+, d0":
            last_source = cursor
            if last_source in reads:
                reads[last_source].append(address)
            cursor += 1
        elif mnemonic == "move.w" and operands.startswith("(a1, d0.w * 2),"):
            if last_source in lookups:
                previous = by_address.get(address - 2)
                if previous != ("ext.w", "d0"):
                    raise AuditStop("SIGNED_LOOKUP_LINK_MISSING")
                lookups[last_source].append(address)

    if any(len(reads[offset]) != 1 for offset in reads):
        raise AuditStop("TAG_READS_NOT_UNIQUE")
    if any(len(lookups[offset]) != 1 for offset in lookups):
        raise AuditStop("SIGNED_LOOKUPS_NOT_UNIQUE")
    return (
        {offset: sites[0] for offset, sites in reads.items()},
        {offset: sites[0] for offset, sites in lookups.items()},
    )


def _require(condition: bool, reason_code: str) -> None:
    if not condition:
        raise AuditStop(reason_code)


def _checked_file(root: Path, key: str) -> bytes:
    record = PINNED[key]
    path = root / record["path"]
    try:
        payload = path.read_bytes()
    except OSError as error:
        raise AuditInputError("PINNED_INPUT_UNAVAILABLE") from error
    if len(payload) != record["bytes"] or sha256(payload) != record["sha256"]:
        raise AuditInputError("PINNED_INPUT_MISMATCH")
    return payload


def _load_source(root: Path, include_os101: bool) -> dict[str, object]:
    keys = [
        "os202",
        "archive202",
        "provenance",
        "trace202",
        "trace_tool202",
        "anchor_method101",
    ]
    if include_os101:
        keys.append("os101")
    sources = {key: _checked_file(root, key) for key in keys}

    try:
        provenance_document = json.loads(sources["provenance"])
        trace = json.loads(sources["trace202"])
        provenance = provenance_document["details"]
        handler = int(trace["handler"])
    except (ValueError, KeyError, TypeError) as error:
        raise AuditInputError("PINNED_METADATA_INVALID") from error

    try:
        reconstructed = note_on.load_image(root / PINNED["archive202"]["path"], provenance)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise AuditInputError("OS202_RECONSTRUCTION_FAILED") from error
    os202 = sources["os202"]
    if reconstructed.data != os202 or reconstructed.base != IMAGE_BASE:
        raise AuditInputError("OS202_RECONSTRUCTION_MISMATCH")

    image202 = cpu.Image(
        os202,
        reconstructed.base,
        reconstructed.data_spans,
    )
    return {
        "sources": sources,
        "provenance": provenance,
        "trace": trace,
        "handler": handler,
        "image202": image202,
        "os202": os202,
    }


def _registration_source(provenance: dict[str, object], handler: int) -> int:
    native = provenance["native_loader"]
    registrations = native["native_registrations"]
    tag20 = [
        (module, write)
        for module in registrations
        for write in module.get("writes", [])
        if int(write[0]) == 0x20
    ]
    _require(len(tag20) == 1, "TAG20_REGISTRATION_NOT_UNIQUE")
    _, write = tag20[0]
    _require(int(write[2]) == handler, "TAG20_TARGET_MISMATCH")
    return int(write[1])


def _decode_sequence(image: object, start: int, count: int, signature_end: int) -> list[tuple[str, int]]:
    decoded: list[tuple[str, int]] = []
    address = start
    for _ in range(count):
        instruction = image.decode(address)
        if instruction is None or address >= signature_end:
            raise AuditStop("ANCHOR_DECODE_INCOMPLETE")
        decoded.append((instruction.mnemonic, instruction.size))
        address += instruction.size
    return decoded


def _instruction_addresses(image: object, start: int, count: int, signature_end: int) -> set[int]:
    addresses: set[int] = set()
    address = start
    for _ in range(count):
        instruction = image.decode(address)
        if instruction is None or address >= signature_end:
            raise AuditStop("ANCHOR_DECODE_INCOMPLETE")
        addresses.add(address)
        address += instruction.size
    return addresses


def _derive_anchors(source: dict[str, object]) -> list[dict[str, object]]:
    image = source["image202"]
    data = source["os202"]
    trace = source["trace"]
    handler = source["handler"]

    rows = [
        (int(address), mnemonic, operands)
        for address, mnemonic, operands in trace["handler_instructions"]
    ]
    for address, mnemonic, operands in rows:
        if handler <= address <= handler + TRACE_FIELD_LIMIT:
            instruction = image.decode(address)
            _require(
                instruction is not None
                and instruction.mnemonic == mnemonic
                and instruction.op_str == operands,
                "SOURCE_TRACE_IMAGE_MISMATCH",
            )
    read_sites, lookup_sites = trace_tag_fields(rows, handler)
    _require(set(read_sites) == {3, 12} and set(lookup_sites) == {3, 12}, "SOURCE_TAG_TRACE_MISMATCH")

    anchors: list[dict[str, object]] = []
    for kind, source_offset, length, instruction_count in ANCHOR_SPECS:
        if kind == "registration":
            site = _registration_source(source["provenance"], handler)
        else:
            site = read_sites[int(source_offset)]
        signature = image.read(site, length)
        _require(signature is not None and len(signature) == length, "SOURCE_ANCHOR_OUT_OF_BOUNDS")
        _require(len(find_all(data, signature)) == 1, "SOURCE_ANCHOR_NOT_UNIQUE")
        sequence = _decode_sequence(image, site, instruction_count, site + length)
        anchors.append(
            {
                "kind": kind,
                "length": length,
                "sha256": sha256(signature),
                "source_occurrences": 1,
                "sequence": sequence,
                "source_site": site,
            }
        )
    return anchors


def _selection_record(source: dict[str, object], anchors: list[dict[str, object]]) -> dict[str, object]:
    return {
        "schema_version": 1,
        "task": TASK,
        "source_sha256": {
            key: PINNED[key]["sha256"]
            for key in ("os202", "archive202", "provenance", "trace202", "trace_tool202")
        },
        "anchors": [
            {
                "kind": anchor["kind"],
                "length": anchor["length"],
                "sha256": anchor["sha256"],
                "source_occurrences": anchor["source_occurrences"],
            }
            for anchor in anchors
        ],
    }


def freeze_selection(root: Path, selection_path: Path) -> dict[str, object]:
    source = _load_source(root, include_os101=False)
    anchors = _derive_anchors(source)
    selection = _selection_record(source, anchors)
    selection_path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(selection, indent=2, sort_keys=True) + "\n").encode("utf-8")
    try:
        with selection_path.open("xb") as target:
            target.write(encoded)
    except FileExistsError:
        if selection_path.read_bytes() != encoded:
            raise AuditInputError("LOCAL_SELECTION_ALREADY_EXISTS")
    return {
        "task": TASK,
        "mode": "freeze-selection",
        "status": "READY",
        "source_inputs_verified": 6,
        "source_anchors_unique": len(anchors),
    }


def _verify_selection(selection_path: Path, source: dict[str, object], anchors: list[dict[str, object]]) -> None:
    try:
        saved = json.loads(selection_path.read_bytes())
    except (OSError, ValueError) as error:
        raise AuditInputError("LOCAL_SELECTION_UNAVAILABLE_OR_INVALID") from error
    expected = _selection_record(source, anchors)
    if saved != expected:
        raise AuditInputError("LOCAL_SELECTION_MISMATCH")


def _match_anchor(data: bytes, image: object, anchor: dict[str, object]) -> tuple[int, int]:
    source_site = int(anchor["source_site"])
    source_delta = source_site - int(image.base)
    signature = image.read(source_site, int(anchor["length"]))
    _require(signature is not None, "SOURCE_ANCHOR_OUT_OF_BOUNDS")

    matches = find_all(data, signature)
    _require(len(matches) == 1, "OS101_ANCHOR_NOT_UNIQUE")
    target_offset = matches[0]
    _require((IMAGE_BASE + target_offset) % 2 == 0, "OS101_ANCHOR_UNALIGNED")
    target_site = IMAGE_BASE + target_offset
    target_image = cpu.Image(data, IMAGE_BASE)
    sequence = _decode_sequence(
        target_image,
        target_site,
        len(anchor["sequence"]),
        target_site + int(anchor["length"]),
    )
    _require(sequence == anchor["sequence"], "OS101_INSTRUCTION_SEQUENCE_MISMATCH")

    shifted = data[target_offset + 2 : target_offset + 2 + len(signature)] == signature
    reversed_matches = find_all(data, reverse_word_order(signature))
    _require(not shifted and not reversed_matches, "OS101_NEGATIVE_CONTROL_FAILED")
    return source_delta, target_site


def audit_os101(root: Path, selection_path: Path) -> dict[str, object]:
    source = _load_source(root, include_os101=False)
    anchors = _derive_anchors(source)
    _verify_selection(selection_path, source, anchors)

    os101 = _checked_file(root, "os101")
    image101 = cpu.Image(os101, IMAGE_BASE)
    shifts: list[int] = []
    matched_sites: dict[str, int] = {}
    for anchor in anchors:
        source_delta, target_site = _match_anchor(os101, source["image202"], anchor)
        matched_sites[str(anchor["kind"])] = target_site
        shifts.append(target_site - (IMAGE_BASE + source_delta))
    _require(len(set(shifts)) == 1, "ANCHOR_RELOCATION_NOT_COMMON")

    handler202 = int(source["handler"])
    handler101 = handler202 + shifts[0]
    expected_read_offsets = {
        kind: int(anchor["source_site"]) - handler202
        for kind, anchor in zip(("read3", "read12", "registration"), anchors, strict=True)
        if kind.startswith("read")
    }
    _require(
        matched_sites["read3"] - expected_read_offsets["read3"] == handler101
        and matched_sites["read12"] - expected_read_offsets["read12"] == handler101,
        "OS101_HANDLER_ENTRY_NOT_UNIQUE",
    )
    _require(
        matched_sites["registration"] - int(
            next(anchor["source_site"] for anchor in anchors if anchor["kind"] == "registration")
        )
        == shifts[0],
        "OS101_REGISTRATION_TARGET_LINK_MISSING",
    )

    routine = cpu.walk(
        image101,
        handler101,
        lower=handler101,
        upper=handler101 + HANDLER_WINDOW,
        limit=HANDLER_INSTRUCTION_LIMIT,
    )
    _require(not routine.limited, "OS101_TRACE_LIMIT_REACHED")
    _require(len(routine.nodes) <= HANDLER_INSTRUCTION_LIMIT, "OS101_TRACE_OVER_BUDGET")
    rows101 = [
        (int(instruction.address), instruction.mnemonic, instruction.op_str)
        for instruction in routine.nodes.values()
    ]
    reads101, lookups101 = trace_tag_fields(rows101, handler101)
    _require(set(reads101) == {3, 12} and set(lookups101) == {3, 12}, "OS101_TAG_TRACE_MISMATCH")
    _require(
        all(reads101[offset] == matched_sites[f"read{offset}"] for offset in (3, 12)),
        "OS101_READ_ANCHOR_TRACE_MISMATCH",
    )
    static_positions = set(routine.nodes)
    for anchor in anchors:
        site = matched_sites[str(anchor["kind"])]
        static_positions.update(
            _instruction_addresses(
                image101,
                site,
                len(anchor["sequence"]),
                site + int(anchor["length"]),
            )
        )
    _require(len(static_positions) <= HANDLER_INSTRUCTION_LIMIT, "OS101_STATIC_POSITION_BUDGET_EXCEEDED")

    return {
        "task": TASK,
        "mode": "audit",
        "status": "GO_STRUCTURAL_OS101_MATCH",
        "editing_authorized": False,
        "runtime_link_verified": False,
        "source_inputs_verified": 7,
        "os202_reconstruction_match": True,
        "source_tag20_registrations": 1,
        "anchors_selected": len(anchors),
        "os101_unique_matches": len(matched_sites),
        "common_relocation": True,
        "negative_controls_passed": len(anchors) * 2,
        "source_offsets_verified": 2,
        "os101_rooted_trace_instructions": len(routine.nodes),
        "os101_static_instruction_positions": len(static_positions),
        "os101_trace_limited": False,
        "replays": 0,
        "physical_operations": 0,
    }


def _selection_default() -> Path:
    local_root = Path(os.environ.get("LOCALAPPDATA", "")) / "Pc1xResearch"
    return local_root / "C-PC1X-091" / "anchor-selection.json"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", required=True, choices=("freeze-selection", "audit"))
    parser.add_argument("--selection", type=Path, default=_selection_default())
    arguments = parser.parse_args(argv)
    root = Path(os.environ.get("LOCALAPPDATA", "")) / "Pc1xResearch"

    try:
        if arguments.mode == "freeze-selection":
            result = freeze_selection(root, arguments.selection)
        else:
            result = audit_os101(root, arguments.selection)
        print(json.dumps(result, sort_keys=True))
        return 0
    except AuditStop as error:
        print(
            json.dumps(
                {
                    "task": TASK,
                    "mode": arguments.mode,
                    "status": "NO_GO",
                    "reason_code": error.reason_code,
                    "raw_output": False,
                },
                sort_keys=True,
            )
        )
        return 0
    except AuditInputError as error:
        print(
            json.dumps(
                {
                    "task": TASK,
                    "mode": arguments.mode,
                    "status": "INPUT_INVALID",
                    "reason_code": str(error),
                    "raw_output": False,
                },
                sort_keys=True,
            )
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
