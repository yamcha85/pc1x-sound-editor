"""Compare existing PC1X witness coordinates; output aggregate metadata only."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from .solar_triangulation import decode_reported_form1_frame

PINS = {
    "image": "36bfd788a01d08dcb30f6f0b448b3a3ca914b9d315e8aade78c957b69ebde725",
    "provenance": "58ef70d72b20ea6083f83d00b9cad1803c49895e1e5251ec80c1639ab348a318",
    "prior068": "79e7ce7aadb51df37a0df0fd47425ec81e1257f8c2df75cf8b501ea0b1f1bcd8",
    "prior069": "63bf147f6bfa1256e3af93c09f4710dd6dcc855e4e323b407418eb7338c877e5",
    "prior073": "7afa507567f7b1b640ec66d3b85fcfe2140eef1eb170ff7ebd2487cea05d97db",
    "manager": "d4a2d13a95b847590b529a764dabc7a9a502feb12912e11347acf2e5c2e96c0d",
    "capture101": "44ed6e939120de4722c919841187c8daa5cbc5d39a042b9d74487a43e8262893",
}


def geometry(image, case, layouts):
    block = case["block"]
    if case["inputs"] != [block + 2, block + 3]:
        raise ValueError("word coordinate disagrees with retained witness")
    expected = layouts[case["program"]]
    if expected["partition"] != case["partition"] or expected["expected"] != expected["predicted"]:
        raise ValueError("layout witness identity mismatch")
    if block + 32 not in expected["expected"]:
        raise ValueError("DSP block is not in retained layout")
    p = case["rom"] - 65536 + block
    if p < 0 or p + 80 > len(image):
        raise ValueError("witness outside image")
    return tuple(image[p + off] for off in (0, 32, 48, 64)) == (0x40, 0x50, 0x51, 0x52)


def run(paths):
    data = {key: Path(paths[key]).read_bytes() for key in PINS}
    for key, value in data.items():
        if hashlib.sha256(value).hexdigest() != PINS[key]:
            raise ValueError("input hash mismatch: " + key)
    provenance, prior, witnesses, frontier = (json.loads(data[key]) for key in
                                               ("provenance", "prior068", "prior069", "prior073"))
    layouts = {row["record_number"]: row for row in provenance["details"]["layout_validation"]}
    sizes = provenance["details"]["tag_sizes"]
    if [sizes[str(tag)] for tag in (64, 80, 81, 82)] != [32, 16, 16, 16]:
        raise ValueError("tag sizes differ from prior scanner")
    by_identity = {}
    for entry in prior["witnesses"]:
        case = entry["case"]
        key = (case["program"], case["partition"], case["layer"])
        by_identity.setdefault(key, []).append(entry)
    matched = Counter()
    for row in witnesses:
        key = (row["program"], row["partition"], row["layer_offset"])
        candidates = [x for x in by_identity[key] if x.get("word_consumed")]
        if len(candidates) != 1:
            raise ValueError("ambiguous or missing retained 068 witness")
        case = candidates[0]["case"]
        if not geometry(data["image"], case, layouts):
            raise ValueError("retained witness tags do not match image")
        if row["partition"] not in frontier:
            raise ValueError("missing 073 witness partition")
        a = frontier[row["partition"]]
        if not all(a[name]["state"] == "verified" for name in ("baseline", "word_first", "word_second")):
            raise ValueError("073 witness not verified")
        shifted = dict(case, inputs=[case["block"] + 3, case["block"] + 4])
        try:
            geometry(data["image"], shifted, layouts)
        except ValueError:
            rejected = True
        else:
            rejected = False
        matched.update(witnesses=1, anchored=int(row["anchored"]),
                       algorithm_candidate_2=int(row["algorithm_candidate"] == 2),
                       shifted_input_rejected=int(rejected))
    expanded = {}
    for name, source, base in (("manager", data["manager"], 50568),
                               ("capture101", decode_reported_form1_frame(data["capture101"])["decoded_body"], 290)):
        expanded[name] = sum(tuple(source[base + 150 + i * 232 + j] for j in (0, 32, 48, 64))
                             == (0x40, 0x50, 0x51, 0x52) for i in range(4))
    return {"os_version": "2.02", "tag_total_lengths": [32, 16, 16, 16],
            "word_relative_offsets": [2, 3], "keymap_candidate_relative_offsets": [8, 12],
            "algorithm_candidate_relative_offset": 30, "dsp_coarse_candidate_relative_offset": 2,
            "witnesses_069_073": dict(matched), "expanded_layer_tag_matches": expanded,
            "external_source_status": "NOT SUPPLIED TO CHECK",
            "keymap_identity_in_rom": "UNKNOWN", "pc1x_musical_semantics": "UNKNOWN"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in PINS:
        parser.add_argument(key, type=Path)
    print(json.dumps(run(vars(parser.parse_args())), indent=2))


if __name__ == "__main__":
    main()
