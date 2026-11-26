import hashlib
import json
import unittest
from unittest.mock import patch

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import cpu32_trace as cpu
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

    def test_taken_tag_guard_must_leave_the_indexed_path(self):
        wrong_target = fixture({0: "4240 101b 6f07 207504f0 4e90 4e75"})
        with self.assertRaisesRegex(ValueError, "rejected tag branch"):
            edges.dispatch_references(wrong_target, BASE)
        jumps_to_indirect_call = fixture({0: "4240 101b 6f04 207504f0 4e90 4e75"})
        with self.assertRaises(ValueError):
            edges.dispatch_references(jumps_to_indirect_call, BASE)

    def test_factory_provenance_rejects_empty_truncated_and_edited_content(self):
        records = [{"size": 12, "family": 138, "address": BASE + 8},
                   {"size": 10, "family": 100, "address": BASE + 24}]

        def encode(objects):
            return json.dumps({"factory_objects": objects}).encode("utf-8")

        raw = encode(records)
        with patch.object(edges, "PROVENANCE_SHA256", hashlib.sha256(raw).hexdigest()):
            self.assertEqual(edges.verify_provenance(raw)["factory_objects"], records)
            altered = [records[0], dict(records[1], size=12)]
            for variant in ([], records[:1], altered):
                with self.subTest(variant=variant), self.assertRaisesRegex(ValueError, "pinned PC1X-064"):
                    edges.verify_provenance(encode(variant))

    def test_factory_geometry_rejects_overlap_order_and_invalid_size(self):
        first = {"size": 12, "family": 138, "address": BASE + 8}
        second = {"size": 10, "family": 100, "address": BASE + 20}
        image = fixture({})
        with patch.object(edges, "FACTORY_COUNTS", (2, 1)):
            self.assertEqual(edges.factory_spans(image, [first, second]), [(BASE + 8, BASE + 20), (BASE + 20, BASE + 30)])
            for records in ([second, first], [first, dict(second, address=BASE + 18)],
                            [first, dict(second, size=0)], [first, dict(second, size=512)]):
                with self.subTest(records=records), self.assertRaisesRegex(ValueError, "outside ROM"):
                    edges.factory_spans(image, records)

    def test_lisa_lea_and_pea_form_addresses_without_memory_access(self):
        image = fixture({0: "41f900010080 487900010080 303900010080 33c000010084 4eb900010088 4e75"})
        routine = cpu.walk(image, BASE)
        actual = edges.absolute_references(routine.nodes.values(), edges.Window(BASE + 0x80, BASE + 0x100, True, True))
        self.assertEqual([kind for _, kind, _ in actual], ["address", "address", "read", "write", "unclassified"])

    def test_cursor_only_handler_rejects_added_memory_access(self):
        only = fixture({0: "47eb000f 4e75"})
        reads_first = fixture({0: "1013 47eb000f 4e75"})
        self.assertEqual(edges.cursor_advance(only, BASE), 15)
        self.assertIsNone(edges.cursor_advance(reads_first, BASE))


if __name__ == "__main__":
    unittest.main()
