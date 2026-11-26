import unittest
from unittest.mock import patch

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import cpu32_trace as cpu
from tools.pc1x_discovery import pc1x_runtime_layer as runtime
from tools.pc1x_discovery import pc1x_threaded_parameter_probe as probe


class ThreadedParameterProbeTests(unittest.TestCase):
    def test_memory_map_uses_the_digest_of_the_whole_artifact(self):
        raw = b'{"slots":[4,8]}'
        with patch.object(probe, "MEMORY_MAP_SHA256", probe.alignment.sha(raw)):
            self.assertEqual(probe.verify_memory_map(raw), {"slots": [4, 8]})
            with self.assertRaisesRegex(ValueError, "pinned PC1X-065"):
                probe.verify_memory_map(raw.replace(b"8", b"9"))

    def test_signed_wire_bytes_stay_signed_through_storage(self):
        self.assertEqual(probe.packed_word(4, 0xff, 25), 99)
        self.assertEqual(probe.packed_word(0xfe, 0x80, 25), -178)
        self.assertEqual(probe.packed_word(0x80, 0, 512), 0)

    def test_consumed_bytes_must_reach_the_same_destination_register(self):
        machine = "41fa004e 24c8 528b 101b 4880 c1fc001e 121b 4881 d041 34c0"
        result = probe.describe_conversion(fixture({0: machine}), BASE)
        self.assertEqual(result["callback"], BASE + 0x50)
        self.assertEqual((result["offset_from_tag"], result["output_offset"], result["multiplier"]), (2, 4, 30))
        wrong_register = machine.replace("d041", "d042")
        with self.assertRaisesRegex(ValueError, "register flow"):
            probe.describe_conversion(fixture({0: wrong_register}), BASE)

    def test_callback_consumes_the_word_from_the_serialized_stream(self):
        machine = "294a0016 41fa000c 24c8 305b 41e8002a"
        self.assertEqual(probe.describe_callback(fixture({0: machine}), BASE),
                         {"word_read": BASE + 10, "signed_offset": 42})
        wrong_cursor = machine.replace("305b", "305a")
        with self.assertRaisesRegex(ValueError, "incoming cursor"):
            probe.describe_callback(fixture({0: wrong_cursor}), BASE)

    def test_published_layer_root_and_unadjusted_runtime_entry(self):
        code = {
            0: "41ec0030 2d48fff0 4e75",
            0x20: "224a 41fa002c 24c8 206efff0 2089 2d4afff0 4e75",
            0x80: "286e0008 266c0030 205b 4e90 4e75",
        }
        image = fixture(code)
        root, entry, publication = runtime.publisher(cpu.walk(image, BASE), cpu.walk(image, BASE + 0x20))
        self.assertEqual((root, entry, publication), (0x30, BASE + 0x50, BASE + 0x2c))
        reader = BASE + 0x80
        self.assertEqual(runtime.note_dispatch({reader: cpu.walk(image, reader)}, root),
                         (reader, reader + 10, reader + 4, reader + 8))
        adjusted = fixture({0x80: code[0x80].replace("4e90", "4ea8fffc")})
        with self.assertRaisesRegex(ValueError, "unadjusted runtime"):
            runtime.note_dispatch({reader: cpu.walk(adjusted, reader)}, root)

    def test_indexed_program_object_reaches_first_call_argument(self):
        machine = "41edff00 302f0008 48c0 e588 d1c0 2650 2f0b 6110 4e75"
        self.assertEqual(runtime.indexed_source(cpu.walk(fixture({0: machine}), BASE), BASE + 18), (-256, BASE))
        wrong_stride = machine.replace("e588", "e788")
        self.assertIsNone(runtime.indexed_source(cpu.walk(fixture({0: wrong_stride}), BASE), BASE + 18))


if __name__ == "__main__":
    unittest.main()
