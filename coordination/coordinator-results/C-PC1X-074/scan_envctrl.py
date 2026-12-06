"""Count exact ENVCTRL table fingerprints in the two pinned images."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from tools.pc1x_discovery.frq_external_crosscheck import NAMES_BLOB, blob_id
from tools.pc1x_discovery.frq_firmware_anchor import PC1_SHA, PC2_SHA, occurrences


def read_table(source):
    if blob_id(source) != NAMES_BLOB:
        raise ValueError("unexpected krznames.cpp Git blob")
    match = re.search(
        rb"float getEnvCtrl\([^)]*\)\s*\{[^}]*?valtab\[\]\s*=\s*\{([\d,\s]+)\}",
        source,
    )
    if match is None:
        raise ValueError("missing ENVCTRL table")
    values = tuple(int(value) for value in re.findall(rb"\d+", match[1]))
    if len(values) != 87:
        raise ValueError("unexpected ENVCTRL length")
    return values


def fingerprints(table):
    # The central adjacent entries at indices 43 and 44 are the fixed control.
    swapped = list(table)
    if swapped[43] == swapped[44]:
        raise ValueError("control does not alter the table")
    swapped[43], swapped[44] = swapped[44], swapped[43]
    return {
        f"{label}{width * 8}": tuple(
            b"".join(value.to_bytes(width, order) for value in values)
            for values in (table, swapped)
        )
        for label, order in (("be", "big"), ("le", "little"))
        for width in (2, 4)
    }


def count(image, pattern):
    return {"even": len(occurrences(image, pattern)), "odd": len(occurrences(image[1:], pattern))}


def check_fixture():
    table = tuple(range(100, 187))
    for signature, control in fingerprints(table).values():
        image = b"\xff\xff" + signature + b"\xff" + signature + b"\xff" + control
        if count(image, signature) != {"even": 1, "odd": 1} or count(image, control) != {"even": 1, "odd": 0}:
            raise ValueError("alignment or swap fixture failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "pc1_image", "pc2_image"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    check_fixture()
    signatures = fingerprints(read_table(args.source.read_bytes()))
    result = {}
    for model, path, digest in (
        ("pc1_os202", args.pc1_image, PC1_SHA),
        ("pc2_os400", args.pc2_image, PC2_SHA),
    ):
        image = path.read_bytes()
        if sha256(image).hexdigest() != digest:
            parser.error(f"{model} image SHA-256 mismatch")
        result[model] = {
            label: {"exact": count(image, signature), "swapped": count(image, control)}
            for label, (signature, control) in signatures.items()
        }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
