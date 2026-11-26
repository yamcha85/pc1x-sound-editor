import unittest

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import pc1x_threaded_parameter_probe as probe


class ThreadedParameterProbeTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
