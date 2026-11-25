import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

from tools.pc1x_discovery import factory_miner as miner
from tools.pc1x_discovery.preset_alignment import NAMES, primary_records

ROOT = Path(__file__).resolve().parents[1]
TRAILER = b"\xfa\xfb"
SYNTHETIC_FIELD = 176


def toy_window(number, layer, corrupt_holdout=False):
    data = bytearray(miner.WIDTH)
    data[0] = number
    data[1] = layer
    data[miner.GUARD - miner.FIRST] = 72
    algorithm = number % 2
    data[miner.ALGORITHM - miner.FIRST] = algorithm
    data[SYNTHETIC_FIELD - miner.FIRST] = 10 + algorithm
    if corrupt_holdout and number % 5 == 0:
        data[SYNTHETIC_FIELD - miner.FIRST] += 1
    data[32:80:16] = b"PQR"
    return bytes(data)


def toy_bank(corrupt_holdout=False):
    records = []
    references = {}
    for number in range(1, 129):
        name = {1: b"Stereo Grand", 2: NAMES[0], 3: NAMES[1]}.get(number, f"Toy {number}".encode())
        windows = tuple(toy_window(number, layer, corrupt_holdout) for layer in range(1 + number % 3))
        if name in NAMES:
            references[name] = tuple(row + TRAILER for row in windows)
        payload = b"\0\1" + name + b"\0" + b"u" * (24 + number % 7) + b"zzz".join(windows) + TRAILER
        record = (0xA800 + number).to_bytes(2, "big") + (4 + len(payload)).to_bytes(2, "big") + payload
        records.append(record)
    return b"".join(records) + bytes.fromhex("a901"), references


def analyze(corrupt_holdout=False, fields=(), bad_record=False):
    image, references = toy_bank(corrupt_holdout)
    records = primary_records(image)
    if bad_record:
        records[b"Toy 20"] = records[b"Toy 20"][:-1] + b"\0"
    atlas = dict(schema_version="0.14", fields=fields)
    sources = {source: "0" * 64 for source in ("archive", "solar", "piano", "atlas")}
    return miner.mine(records, references, atlas, sources)


class FactoryMinerTests(unittest.TestCase):
    def test_bank_rejects_bad_ids_sizes_boundaries_and_ambiguous_names(self):
        image, _ = toy_bank()
        first_size = int.from_bytes(image[2:4], "big")
        first, rest = image[:first_size], image[first_size:]
        variant = first[:6] + b"x" * (first_size - 6) + rest
        duplicated_name = image.replace(b"Toy 11\0", b"Toy 10\0", 1)
        for corrupt in (b"\0\0" + image[2:], image[:2] + b"\0\0" + image[4:],
                        image[:2] + b"\xff\xff" + image[4:], image[:-3], variant, duplicated_name,
                        image + b"Stereo Grand\0", first + rest[:1]):
            with self.subTest(length=len(corrupt)), self.assertRaises(ValueError):
                primary_records(corrupt)

    def test_complete_windows_require_structure_beyond_the_marker_chain(self):
        image, _ = toy_bank()
        record = primary_records(image)[b"Stereo Grand"]
        accepted = miner.locate_program(1, b"Stereo Grand", record, 72, TRAILER)
        self.assertIsNone(accepted.unknown)
        marker = accepted.starts[0]

        overlap = bytearray(record)
        overlap[marker + 1:marker + 49:16] = b"PQR"
        bad_guard = bytearray(record)
        bad_guard[marker - 4] ^= 1
        no_markers = record.replace(b"P", b"J")
        for altered, reason in (
            (overlap, "overlapping_descriptor_windows"),
            (bad_guard, "preceding_guard_mismatch"),
            (record[:-3], "descriptor_window_out_of_bounds"),
            (record + b"x", "terminal_boundary_mismatch"),
            (no_markers, "missing_or_excess_descriptor_markers"),
        ):
            with self.subTest(reason=reason):
                result = miner.locate_program(1, b"Stereo Grand", bytes(altered), 72, TRAILER)
                self.assertEqual(result.unknown, reason)
                self.assertFalse(result.windows)

    def test_anchor_swap_and_wrong_source_hash_fail(self):
        image, references = toy_bank()
        records = primary_records(image)
        with self.assertRaisesRegex(ValueError, "reference capture hash mismatch"):
            miner.reference_windows((b"fake1", b"fake2"))
        with self.assertRaisesRegex(ValueError, "pinned reference"):
            miner.mine(records, dict(zip(NAMES, reversed(references.values()))), {"fields": []}, {})

    def test_synthetic_candidate_survives_holdout_and_preserves_controls(self):
        summary, local = analyze()
        self.assertEqual(summary["coverage"]["programs_per_partition"], dict(anchor=2, discovery=101, holdout=25))
        self.assertEqual(summary["selector_screen"]["new_candidates"], 1)
        self.assertEqual(summary["selector_screen"]["control_trials_with_any_hit"], 0)
        self.assertEqual(summary["anchors"]["alternative_marker_hits"], [0] * 5)
        self.assertEqual(summary["anchors"]["swapped_matches"], 0)
        self.assertEqual(summary["anchors"]["permuted_matches"], 0)
        candidate, = local["candidates"]
        self.assertEqual(candidate["id"], "pc1x-202-primary-layer-byte-176")
        self.assertEqual(candidate["confidence"], "structural_association_only")
        self.assertEqual(len(local["clusters"]), 2)
        self.assertEqual(sum(len(record["windows"]) for record in local["records"]), 257)

    def test_holdout_rejects_candidate_and_atlas_width_deduplicates(self):
        summary, local = analyze(corrupt_holdout=True)
        self.assertEqual(summary["selector_screen"]["rejected_by_holdout"], 1)
        self.assertFalse(local["candidates"])
        field = dict(id="already_catalogued", relative_offset=175, width_bytes=2)
        summary, local = analyze(fields=[field])
        self.assertEqual(summary["selector_screen"]["discovery_hypotheses"], 0)
        self.assertEqual(local["known_layer_positions"][176], ["already_catalogued"])

    def test_control_rejects_association_explained_by_window_count(self):
        def sample(number):
            layer_count = 1 + number % 2
            windows = tuple(toy_window(number, layer) for layer in range(layer_count))
            return miner.Program(number, b"toy", 0, b"", b"", (), windows)

        discovery = [sample(number) for number in range(1, 21)]
        holdout = [sample(number) for number in range(21, 31)]
        candidates, screen = miner.screen_selectors(discovery, holdout, [SYNTHETIC_FIELD])
        self.assertFalse(candidates)
        self.assertEqual(screen["reproduced_by_control"], 1)
        self.assertEqual(screen["control_trials_with_any_hit"], miner.PERMUTATIONS)

    def test_schema_separates_aggregate_and_local_output_including_unknown_records(self):
        summary, local = analyze(bad_record=True)
        self.assertEqual(summary["coverage"]["unknown_records"], 1)
        self.assertEqual(summary["coverage"]["unknown_reasons"], {"terminal_boundary_mismatch": 1})
        schema = json.loads((ROOT / "schemas/pc1x-factory-mining.schema.json").read_bytes())
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        validator.validate(json.loads(json.dumps(summary)))
        validator.validate(json.loads(json.dumps(local)))
        with self.assertRaises(ValidationError):
            validator.validate(dict(local, visibility="aggregate"))
        with self.assertRaises(ValidationError):
            validator.validate(dict(summary, coverage=dict(summary["coverage"], arbitrary_raw_data="0102")))

    def test_local_output_cannot_overwrite_or_enter_a_git_worktree(self):
        with tempfile.TemporaryDirectory() as path:
            folder = Path(path).resolve()
            available = folder / "new.json"
            self.assertEqual(miner.local_destination(available), available)
            available.touch()
            with self.assertRaisesRegex(ValueError, "already exists"):
                miner.local_destination(available)
            (folder / ".git").write_text("gitdir: external", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "outside Git"):
                miner.local_destination(folder / "another.json")


if __name__ == "__main__":
    unittest.main()
