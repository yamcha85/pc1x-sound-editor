from io import BytesIO
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile

from tools.pc1x_discovery import preset_alignment as alignment
from tools.pc1x_discovery.preset_alignment import (
    BLOCK_SIZE, aligned_block, dsp_descriptors, encode_stream, match_descriptors,
    phase_payload, primary_records,
)


class PresetAlignmentTests(unittest.TestCase):
    def setUp(self):
        self.raw = BLOCK_SIZE.to_bytes(4, "big") + bytes(range(256)) * 256 + b"tail"
        self.frame = bytes.fromhex("f0 07 00 30 01 04 02 00 00 00") + encode_stream(self.raw, "msb") + b"\xf7"
        self.bank = b""
        for number in range(1, 129):
            name = b"Stereo Grand" if number == 1 else f"Toy {number}".encode()
            self.bank += (0xA800 + number).to_bytes(2, "big") + (len(name) + 8).to_bytes(2, "big")
            self.bank += b"\0\0" + name + b"\0\0"
        self.bank += bytes.fromhex("a901")

    def test_packing_checks_address_and_padding(self):
        self.assertEqual(aligned_block(self.frame, BLOCK_SIZE), self.raw)
        with self.assertRaises(ValueError):
            aligned_block(self.frame, 0)
        with self.assertRaises(ValueError):
            aligned_block(self.frame[:-2] + bytes([self.frame[-2] | 1]) + self.frame[-1:], BLOCK_SIZE)

    def test_all_phase_controls_cover_equal_payload_lengths(self):
        for phase in range(8):
            data = phase_payload(self.raw, phase)
            self.assertEqual(len(data), BLOCK_SIZE)
            expected = (int.from_bytes(self.raw[4:6], "big") >> (8 - phase)) & 255
            self.assertEqual(expected, data[0])
            self.assertEqual(data[-1], ((255 << phase) | (ord("t") >> (8 - phase))) & 255)
        self.assertEqual(phase_payload(self.raw, 0), self.raw[4:-4])

    def test_record_boundaries_and_anchor(self):
        self.assertEqual(len(primary_records(self.bank)), 128)
        for corrupt in (self.bank[:-2], self.bank + b"Stereo Grand\0",
                        self.bank[:2] + b"\0\x0c" + self.bank[4:]):
            with self.assertRaises(ValueError):
                primary_records(corrupt)

    def test_hash_and_parse_use_the_same_archive_snapshot(self):
        snapshot = BytesIO()
        with ZipFile(snapshot, "w") as zip_file:
            zip_file.writestr("test.mid", b"synthetic MIDI")
        data = snapshot.getvalue()
        archive = Mock()
        archive.read_bytes.side_effect = (data, b"changed archive")
        blocks = [bytes([i]) for i in range(31)]
        frames = [dict(data=value) for value in [b"start", *blocks, *blocks[27:31], b"end"]]
        with patch.object(alignment, "ARCHIVE_202_SHA256", alignment.sha(data)), \
                patch.object(alignment, "reconstruct_sysex", return_value=frames) as reconstruct:
            self.assertEqual(alignment.data_blocks(archive), blocks)
        archive.read_bytes.assert_called_once_with()
        reconstruct.assert_called_once_with(b"synthetic MIDI")

    def test_descriptor_controls_and_partial_matches(self):
        body = bytearray(1218)
        for idx in range(4):
            first = 290 + idx * 232 + 182
            body[first:first + 48] = bytes([idx]) * 48
            body[first:first + 48:16] = b"PQR"
        fields = dsp_descriptors(bytes(body))
        record = b"padding".join(fields)
        result = match_descriptors(record, fields)
        self.assertTrue(result["full_ordered_match"] and result["non_overlapping"])
        self.assertEqual(result["permuted_full_matches"], 0)
        switched = match_descriptors(record, fields[::-1])
        self.assertFalse(switched["full_ordered_match"])
        self.assertEqual(switched["permuted_full_matches"], 1)
        self.assertFalse(match_descriptors(record[:-1], fields)["full_ordered_match"])
        with self.assertRaises(ValueError):
            dsp_descriptors(bytes(1218))
