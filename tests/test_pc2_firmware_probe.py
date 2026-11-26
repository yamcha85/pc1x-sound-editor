import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from tools.pc1x_discovery import pc2_firmware_probe as probe


class Pc2FirmwareProbeTests(unittest.TestCase):
    def test_archive_hash_and_frame_count_are_required_before_decoding(self):
        with TemporaryDirectory() as tmp:
            archive = Path(tmp) / "input.zip"
            with ZipFile(archive, "w") as output:
                output.writestr(probe.MIDI_PATH, b"synthetic")
            raw = archive.read_bytes()
            with self.assertRaisesRegex(ValueError, "archive hash"):
                probe.decode(archive)
            with patch.object(probe, "ARCHIVE_SHA", probe.sha(raw)), \
                    patch.object(probe, "reconstruct_sysex", return_value=[]):
                with self.assertRaisesRegex(ValueError, "framing"):
                    probe.decode(archive)
            self.assertEqual(archive.read_bytes(), raw)

    def test_output_cannot_alias_input_or_live_inside_checkout(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            image = root / "image"
            image.write_bytes(b"keep")
            with self.assertRaisesRegex(ValueError, "differ"):
                probe.new_output(image, private=True, inputs=(image,))
            (root / ".git").write_text("gitdir: synthetic")
            with self.assertRaisesRegex(ValueError, "outside Git"):
                probe.new_output(root / "private.bin", private=True)
            self.assertEqual(image.read_bytes(), b"keep")
