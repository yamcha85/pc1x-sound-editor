import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from probe_sound_engine import encode_stream
from validate_pc1x_next_os101 import decode_reported_form1_frame, analyze

EVIDENCE = json.loads(
    (Path(__file__).resolve().parents[1] / "evidence" /
     "pc1x-next-os101-solar-lead.json").read_text(encoding="utf-8")
)


def build_frame(decoded_body: bytes) -> bytes:
    # Synthetic fixed 25-byte wrapper: real header remains unknown.
    prefix = b"\xf0\x07" + b"\x00" * 23
    encoded = encode_stream(decoded_body, "msb")
    return prefix + encoded + bytes([sum(encoded) & 0x7f, 0xf7])


def fixture():
    original = bytearray(1218)
    original[453] = original[685] = 174
    original[917] = original[1149] = 177
    original[474] = 0xf4
    keymap = bytearray(original)
    keymap[453] = 177
    filt = bytearray(original)
    filt[474] = 0
    return tuple(build_frame(bytes(x)) for x in (original, keymap, filt))


class TestPC1XNextOS101MetadataValidator(unittest.TestCase):
    def test_expected_size_and_checksum(self):
        baseline, *_ = fixture()
        parsed = decode_reported_form1_frame(baseline, 1218)
        self.assertEqual(parsed["frame_bytes"], 1419)
        self.assertEqual(parsed["prefix_bytes"], 25)
        self.assertEqual(parsed["encoded_body_bytes"], 1392)
        self.assertEqual(parsed["trailing_bits"], 0)
        self.assertTrue(parsed["checksum_verified"])

    def test_exact_field_diffs_and_four_layer_candidate_ids(self):
        result = analyze(*fixture(), EVIDENCE, enforce_hashes=False)
        self.assertTrue(result["diffs"]["candidate_keymap_453"]["exactly_reported_single_byte_change"])
        self.assertTrue(result["diffs"]["candidate_filter_474"]["exactly_reported_single_byte_change"])
        ids = result["candidate_layer_id_values_at_offsets_453_685_917_1149"]
        self.assertEqual(ids["baseline"], [174,174,177,177])
        self.assertEqual(ids["candidate_keymap_453"], [177,174,177,177])
        self.assertFalse(result["independent_local_file_checks_passed"])

    def test_reject_mismatch_with_external_lab_hashes(self):
        with self.assertRaisesRegex(ValueError, "do not match reported hashes"):
            analyze(*fixture(), EVIDENCE, enforce_hashes=True)

    def test_reject_modified_checksum(self):
        baseline, *_ = fixture()
        corrupt = baseline[:-2] + bytes([(baseline[-2] + 1) & 0x7f, 0xf7])
        with self.assertRaisesRegex(ValueError, "checksum"):
            decode_reported_form1_frame(corrupt)


if __name__ == "__main__":
    unittest.main()
