from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from tools.probe_sound_engine import encode_stream
from tools.verify_program_identity import CONTEXT, first_frame_mismatch, verify


def fixture():
    body = bytes((index * 37 + 91) % 256 for index in range(522))
    header = bytes.fromhex("f007007809010a010200040a11") + b"Synthetic\0\x01"
    packed = encode_stream(body, "msb")
    return header + packed + bytes((sum(packed) % 128, 0xF7)), body, len(header)


def check(frame):
    return verify(frame, sha256(frame).hexdigest(), CONTEXT)


class ProgramIdentityTest(unittest.TestCase):
    def test_roundtrip_metadata_has_no_payload(self):
        frame, body, _ = fixture()
        result = check(frame)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["body_bytes"], len(body))
        self.assertIsNone(result["first_mismatch"])
        self.assertEqual(set(result), {"status", "sha256", "body_bytes", "packed_bytes", "frame_bytes", "first_mismatch"})

    def test_rejects_bad_checksum_padding_truncation_width_and_identity(self):
        frame, _, header = fixture()
        pad = frame[header:-3] + bytes((frame[-3] | 1,))
        cases = {
            "checksum": frame[:-2] + bytes((frame[-2] ^ 1, 0xF7)),
            "packing_or_padding": frame[:header] + pad + bytes((sum(pad) % 128, 0xF7)),
            "body_width_or_frame_length": frame[:-5] + b"\xf7",
            "identity_or_envelope": frame[:3] + b"\x79" + frame[4:],
        }
        for expected, invalid in cases.items():
            with self.subTest(expected=expected):
                self.assertEqual(check(invalid)["first_mismatch"], expected)
        self.assertEqual(check(frame[:11] + b"\x0b" + frame[12:])["first_mismatch"], "body_width_or_frame_length")
        self.assertEqual(check(frame[:7] + b"\x03" + frame[8:])["first_mismatch"], "identity_or_envelope")

    def test_rejects_missing_context_and_unexpected_hash(self):
        frame, _, _ = fixture()
        self.assertEqual(verify(frame, sha256(frame).hexdigest(), None)["first_mismatch"], "missing_or_invalid_context")
        self.assertEqual(verify(frame, None, CONTEXT)["first_mismatch"], "missing_or_invalid_context")
        self.assertEqual(verify(frame, "0" * 64, CONTEXT)["first_mismatch"], "input_hash")

    def test_catches_bit_order_opaque_loss_and_header_only_mismatch(self):
        frame, body, header = fixture()
        for mutated in (encode_stream(body, "lsb"), encode_stream(body[:100] + b"\0" + body[101:], "msb")):
            with patch("tools.verify_program_identity.encode_stream", return_value=mutated):
                self.assertEqual(check(frame)["first_mismatch"], "packed_body")
        altered_header = frame[:12] + bytes((frame[12] ^ 1,)) + frame[13:]
        self.assertEqual(frame[header:], altered_header[header:])
        self.assertEqual(first_frame_mismatch(frame, altered_header, header), "selector")

    def test_cli_failure_has_no_frame_or_file_name(self):
        command = [sys.executable, str(ROOT / "tools/verify_program_identity.py"), "not-present.syx"]
        proc = subprocess.run(command, capture_output=True, check=False)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(json.loads(proc.stdout), {"status": "FAIL", "first_mismatch": "input_unavailable"})
        self.assertEqual(proc.stderr, b"")
