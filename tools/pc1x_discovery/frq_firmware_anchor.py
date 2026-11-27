"""Preregistered exact FRQ table scans; detailed offsets remain local only."""
import argparse
import hashlib
import json
from pathlib import Path

from .frq_external_crosscheck import FPARAM_BLOB, NAMES_BLOB, blob_id, definitions
from .local_output import write_json

PC1_SHA = "36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725"
PC2_SHA = "b09e70edd0eb13636cc3143a9ac3fa5323479285039274daac5abb0e9843b09c"
SWAP = (140, 200)  # fixed before scanning either image


def representations(table):
    if len(table) != 255 or table[127] != 0 or any(x < 0 for x in table[127:]):
        raise ValueError("external table does not fit preregistered geometry")
    if table[SWAP[0]] == table[SWAP[1]]:
        raise ValueError("preregistered swap does not change the sequence")
    swapped = list(table)
    swapped[SWAP[0]], swapped[SWAP[1]] = swapped[SWAP[1]], swapped[SWAP[0]]
    def encode(values, width):
        return b"".join(value.to_bytes(width, "big", signed=True) for value in values)
    return {f"be{width * 8}_{part}": (encode(values, width), encode(control, width))
            for width in (2, 4)
            for part, values, control in (("full", table, swapped),
                                          ("nonnegative", table[127:], swapped[127:]))}


def occurrences(image, pattern, start=0, end=None):
    end = len(image) if end is None else end
    if not pattern or not 0 <= start <= end <= len(image):
        raise ValueError("invalid bounded scan")
    positions = []
    pos = start
    while True:
        pos = image.find(pattern, pos, end)
        if pos < 0:
            return positions
        if pos % 2 == 0 and pos + len(pattern) <= end:
            positions.append(pos)
        pos += 1


def scan(image, candidates):
    details = {}
    for label, (signature, control) in candidates.items():
        details[label] = {"matches": occurrences(image, signature),
                          "swapped_matches": occurrences(image, control),
                          "width_bytes": 2 if label.startswith("be16") else 4,
                          "entries": 255 if label.endswith("full") else 128}
    summary = {}
    independent = 0
    for width in (16, 32):
        full = details[f"be{width}_full"]
        half = details[f"be{width}_nonnegative"]
        nested = sum(pos - 127 * (width // 8) in full["matches"] for pos in half["matches"])
        independent += len(full["matches"]) + len(half["matches"]) - nested
        for name, row in (("full", full), ("nonnegative", half)):
            summary[f"be{width}_{name}"] = {"entries": row["entries"], "width_bytes": row["width_bytes"],
                                             "matches": len(row["matches"]),
                                             "swapped_matches": len(row["swapped_matches"]),
                                             "nested_in_full": nested if name == "nonnegative" else 0}
    return {"representations": summary, "independent_candidates": independent}, details


def run(names, fparam, pc1, pc2):
    raw = [Path(path).read_bytes() for path in (names, fparam, pc1, pc2)]
    if (blob_id(raw[0]), blob_id(raw[1]), hashlib.sha256(raw[2]).hexdigest(), hashlib.sha256(raw[3]).hexdigest()) != (
            NAMES_BLOB, FPARAM_BLOB, PC1_SHA, PC2_SHA):
        raise ValueError("source or firmware hash mismatch")
    table, _, _, _ = definitions(raw[0].decode("utf-8"), raw[1].decode("utf-8"))
    candidates = representations(table)
    aggregate, details = {}, {}
    for label, image in (("pc1_os202", raw[2]), ("pc2_os400", raw[3])):
        aggregate[label], details[label] = scan(image, candidates)
    aggregate.update(source_hashes_verified=True, image_hashes_verified=True,
                     pc1x_os101="UNKNOWN: no executable image", pc1x_semantics="UNKNOWN", writable_fields=0)
    return aggregate, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("names", "fparam", "pc1", "pc2"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--local-output", type=Path, required=True)
    args = parser.parse_args()
    inputs = (args.names, args.fparam, args.pc1, args.pc2)
    try:
        summary, details = run(*inputs)
        write_json(args.local_output, details, private=True, inputs=inputs)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
