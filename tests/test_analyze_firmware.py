import sys
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from analyze_firmware import reconstruct_sysex, summarize_mid, inspect_archive


def smf(track: bytes) -> bytes:
    return (b"MThd" + struct.pack(">IHHH", 6, 0, 1, 96)
            + b"MTrk" + struct.pack(">I", len(track)) + track)


class TestFirmwareAnalyzer(unittest.TestCase):
    def test_fragment_reassembly(self):
        midi = smf(b"\x00\xF0\x03\x07\x01\x02\x00\xF7\x02\x03\x04"
                   b"\x00\xF7\x02\x05\xF7\x00\xFF\x2F\x00")
        segments = reconstruct_sysex(midi)
        self.assertEqual(len(segments), 1)
        self.assertEqual(segments[0]["data"],
                         b"\xF0\x07\x01\x02\x03\x04\x05\xF7")
        self.assertEqual(segments[0]["fragments"], 3)
        self.assertEqual(summarize_mid("test.mid", midi)["logical_sysex_messages"], 1)

    def test_multiple_messages(self):
        midi = smf(b"\x00\xF0\x02\x07\xF7\x00\xF0\x02\x07\xF7"
                   b"\x00\xFF\x2F\x00")
        self.assertEqual(len(reconstruct_sysex(midi)), 2)

    def test_truncated(self):
        with self.assertRaises(ValueError):
            reconstruct_sysex(smf(b"\x00\xF0\x01\x07\x00\xFF\x2F\x00"))

    def test_zip(self):
        midi = smf(b"\x00\xF0\x02\x07\xF7\x00\xFF\x2F\x00")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("pc1e202.mid", midi)
                z.writestr("notes.txt", "dummy")
            report = inspect_archive(path)
            self.assertEqual(len(report["midi_files"]), 1)
            self.assertEqual(len(report["members"]), 2)


if __name__ == "__main__":
    unittest.main()
