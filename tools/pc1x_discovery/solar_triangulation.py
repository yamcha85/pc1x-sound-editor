"""Bounded, read-only Solar Lead comparison; emit aggregates, never payloads."""
import argparse
import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from .firmware import MARKERS, decode_reported_form1_frame, marker_offsets, sha
from .preset_alignment import primary_records, dsp_descriptors, PIANO_SHA256

EXPECTED = {
    "pc1": "36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725",
    "pc2": "b09e70edd0eb13636cc3143a9ac3fa5323479285039274daac5abb0e9843b09c",
    "manager": "d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d",
    "solar": "44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893",
    "piano": PIANO_SHA256,
}


def pc2_record(image):
    anchor = b"Stereo Grand\0"
    if image.count(anchor) != 1:
        raise ValueError("ambiguous PC2 bank anchor")
    pos = image.index(anchor) - 6
    found = []
    names = set()
    for number in range(1, 129):
        ident = int.from_bytes(image[pos:pos + 2], "big")
        size = int.from_bytes(image[pos + 2:pos + 4], "big")
        if ident != 0xa800 + number or size < 8 or pos + size > len(image):
            raise ValueError("invalid PC2 bank boundary")
        rec = image[pos:pos + size]
        end = rec.find(b"\0", 6)
        if end < 7:
            raise ValueError("invalid PC2 record name")
        name = rec[6:end]
        if name in names:
            raise ValueError("duplicate PC2 bank name")
        names.add(name)
        if name == b"Solar Lead":
            found.append((number, pos, rec))
        pos += size
    if len(found) != 1 or image[pos] != 0xaa:
        raise ValueError("Solar Lead not unique in PC2 candidate bank")
    return found[0]


def groups(record):
    positions = sorted(p for p in marker_offsets(record, MARKERS) if p + 48 <= len(record))
    if any(b - a < 48 for a, b in zip(positions, positions[1:])):
        raise ValueError("overlapping candidate descriptor groups")
    return positions, [record[p:p + 48] for p in positions]


def compare(a, b):
    if len(a) != 4 or len(b) != 4:
        return {"status": "UNKNOWN: four aligned groups unavailable"}
    differences = [sum(x != y for x, y in zip(u, v)) for u, v in zip(a, b)]
    return {"groups_exact": sum(x == 0 for x in differences),
            "first_16_exact": a[0][:16] == b[0][:16],
            "different_bytes_per_group": differences,
            "selector_differences": sum(u[j] != v[j] for u, v in zip(a, b) for j in (1, 17, 33)),
            "other_differences": sum(sum(x != y for j, (x, y) in enumerate(zip(u, v)) if j not in (1, 17, 33))
                                     for u, v in zip(a, b))}


def run(paths):
    raw = {name: Path(path).read_bytes() for name, path in paths.items()}
    for name, data in raw.items():
        if sha(data) != EXPECTED[name]:
            raise ValueError("input hash mismatch: " + name)
    solar = decode_reported_form1_frame(raw["solar"])["decoded_body"]
    piano = decode_reported_form1_frame(raw["piano"])["decoded_body"]
    sd, pd = dsp_descriptors(solar), dsp_descriptors(piano)
    pc1 = primary_records(raw["pc1"])
    p1pos, p1 = groups(pc1[b"Solar Lead"])
    p2num, p2start, p2rec = pc2_record(raw["pc2"])
    p2pos, p2 = groups(p2rec)
    # The A1 offsets and 232-byte layer stride are documented in PC1X-009.
    m = raw["manager"]
    starts = [50374 + 194 + i * 232 for i in range(4)]
    mg = [m[x + 182:x + 230] for x in starts]
    if any(len(g) != 48 or tuple(g[::16]) != MARKERS for g in mg):
        raise ValueError("manager descriptor geometry not established")
    def keymaps(body, base):
        return [[int.from_bytes(body[base + i * 232 + j:base + i * 232 + j + 2], "big")
                 for i in range(4)] for j in (158, 162)]
    km_solar = keymaps(solar, 290)
    km_manager = keymaps(m, starts[0])
    expected = [174, 174, 177, 177]
    # Different layers are swapped; neither identical groups nor raw bytes are exported.
    swapped = [sd[2], sd[1], sd[0], sd[3]]
    return {"hashes": EXPECTED, "pc2": {"number": p2num, "record_offset": p2start,
            "record_bytes": len(p2rec), "candidate_group_offsets": p2pos},
            "pc1": {"record_bytes": len(pc1[b"Solar Lead"]), "group_offsets": p1pos},
            "manager": {"container_bytes": len(m), "layer_starts": starts,
                        "first_selector_is_02": mg[0][1] == 2},
            "solar_body_bytes": len(solar), "piano_body_bytes": len(piano),
            "comparisons": {"pc1_vs_capture": compare(p1, sd),
                            "manager_vs_capture": compare(mg, sd),
                            "pc2_candidate_vs_capture": compare(p2, sd),
                            "pc2_candidate_vs_manager": compare(p2, mg)},
            "keymaps": {"capture": km_solar, "manager": km_manager,
                        "capture_matches_prediction": [x == expected for x in km_solar],
                        "manager_matches_prediction": [x == expected for x in km_manager],
                        "pc1_rom": "UNKNOWN: projection not established",
                        "pc2_rom": "UNKNOWN: projection not established"},
            "negative_controls": {"swapped_layers_vs_pc1": compare(p1, swapped),
                                  "piano_capture_vs_pc1_solar": compare(p1, pd)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in EXPECTED:
        parser.add_argument(name, type=Path)
    print(json.dumps(run(vars(parser.parse_args())), indent=2))


if __name__ == "__main__":
    main()
