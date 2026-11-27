import unittest

from tools.pc1x_discovery import cpu32_trace as cpu
from tools.pc1x_discovery.frq_reference_audit import refs


class FrqReferenceAuditTests(unittest.TestCase):
    def test_immediate_address_is_counted_without_proving_read(self):
        # Synthetic MOVEA.L immediate address to A0, followed by padding.
        image = cpu.Image(bytes.fromhex("207c000100104e75") + bytes(32), 65536)
        insn = image.decode(65536)
        summary, details = refs(image, {65536: insn}, 65552, 65554)
        self.assertEqual(summary["decoded_reference_operands"], 1)
        self.assertEqual(summary["immediate_constant_operands"], 1)
        self.assertEqual(details[0]["mode"], "immediate_constant")

    def test_raw_word_is_not_automatically_a_code_reference(self):
        image = cpu.Image(bytes.fromhex("00010010") + bytes(28), 65536)
        summary, details = refs(image, {}, 65552, 65554)
        self.assertEqual(summary["raw_aligned_words"], 1)
        self.assertEqual(summary["decoded_reference_operands"], 0)
        self.assertEqual(details, [])


if __name__ == "__main__":
    unittest.main()
