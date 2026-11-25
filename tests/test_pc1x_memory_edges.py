import unittest

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import pc1x_memory_edges as edges


class MemoryEdgesTests(unittest.TestCase):
    def test_chip_select_requires_active_pin_both_lanes_and_ordinary_space(self):
        read_only = edges.decode_window(0x2007, 0x6830, 3)
        self.assertEqual(read_only, edges.Window(0x200000, 0x300000, True, False))
        writable = edges.decode_window(0x4006, 0x7830, 3)
        self.assertEqual(writable, edges.Window(0x400000, 0x480000, True, True))
        for pin, option in [(1, 0x7830), (3, 0x1830), (3, 0x7800)]:
            with self.subTest(pin=pin, option=option), self.assertRaises(ValueError):
                edges.decode_window(0x4006, option, pin)

    def test_window_cover_does_not_accept_a_gap_or_a_write_only_overlap(self):
        left = edges.Window(0, 32, True, True)
        adjacent = edges.Window(32, 64, True, False)
        gap = edges.Window(33, 64, True, True)
        write_only = edges.Window(32, 64, False, True)
        self.assertTrue(edges.covers([adjacent, left], 30, 35))
        self.assertFalse(edges.covers([left, gap], 30, 35))
        self.assertFalse(edges.covers([left, write_only], 30, 35))
        self.assertFalse(edges.covers([left, adjacent], 35, 35))

    def test_short_absolute_writes_are_sign_extended_for_sim_registers(self):
        image = fixture({0: "31fc0040fa00 31fc0360fa44 4e75"})
        self.assertEqual(edges._imm_word(image.decode(BASE)), (edges.SIMCR, 0x40))
        self.assertEqual(edges._imm_word(image.decode(BASE + 6)), (edges.CSPAR0, 0x360))
        self.assertEqual(edges.configurations(image), {})

    def test_indirect_dispatch_requires_guarded_tag_from_program_cursor(self):
        fixed = fixture({0: "206dfff0 4ed0"})
        self.assertEqual(edges.dispatch_references(fixed, BASE), [(BASE + 4, -16, False)])
        indexed = fixture({0: "4240 101b 6f06 207504f0 4e90 4e75"})
        self.assertEqual(edges.dispatch_references(indexed, BASE), [(BASE + 10, -16, True)])
        wrong_cursor = fixture({0: "4240 101a 6f06 207504f0 4e90 4e75"})
        with self.assertRaisesRegex(ValueError, "does not bound"):
            edges.dispatch_references(wrong_cursor, BASE)

    def test_cursor_only_handler_rejects_added_memory_access(self):
        only = fixture({0: "47eb000f 4e75"})
        reads_first = fixture({0: "1013 47eb000f 4e75"})
        self.assertEqual(edges.cursor_advance(only, BASE), 15)
        self.assertIsNone(edges.cursor_advance(reads_first, BASE))


if __name__ == "__main__":
    unittest.main()
