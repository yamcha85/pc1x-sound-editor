import unittest

from tools.disassemble_candidates import disassemble_windows


class TestCapstone68k(unittest.TestCase):
    def test_cpu32_call_and_return_sequence(self):
        firmware = (b"\x4e\xb9\x00\x00\x12\x34" +  # JSR ($1234).L
                    b"\x4e\x75" +               # RTS
                    b"\x4e\x71" * 8)            # NOPs
        windows = disassemble_windows(firmware)
        self.assertEqual(len(windows), 1)
        self.assertEqual(windows[0]["first_mnemonic"], "jsr")
        self.assertTrue(windows[0]["target_within_24bit_address_space"])
        self.assertTrue(windows[0]["contains_return_in_window"])


if __name__ == "__main__":
    unittest.main()
