import importlib.util
from pathlib import Path
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "coordination"
    / "coordinator-results"
    / "C-PC1X-091"
    / "audit_envctrl_os101.py"
)
SPEC = importlib.util.spec_from_file_location("c_pc1x_091_envctrl_audit", SCRIPT)
AUDIT = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(AUDIT)


class AnchorHelperTests(unittest.TestCase):
    def test_find_all_includes_overlapping_occurrences(self):
        self.assertEqual(AUDIT.find_all(b"aaaa", b"aa"), [0, 1, 2])

    def test_reverse_word_order_keeps_bytes_within_each_word(self):
        self.assertEqual(AUDIT.reverse_word_order(b"\x01\x02\x03\x04"), b"\x03\x04\x01\x02")

    def test_reverse_word_order_rejects_partial_word(self):
        with self.assertRaises(ValueError):
            AUDIT.reverse_word_order(b"\x01\x02\x03")

    def test_cursor_tracking_links_both_tag_offsets_to_signed_lookups(self):
        rows = [
            (0x1000, "addq.l", "#2, a3"),
            (0x1002, "move.b", "(a3)+, d0"),
            (0x1004, "ext.w", "d0"),
            (0x1006, "move.w", "(a1, d0.w * 2), (a2)+"),
            (0x100A, "addq.l", "#8, a3"),
            (0x100C, "move.b", "(a3)+, d0"),
            (0x100E, "ext.w", "d0"),
            (0x1010, "move.w", "(a1, d0.w * 2), (a2)+"),
        ]
        reads, lookups = AUDIT.trace_tag_fields(rows, 0x1000)
        self.assertEqual(reads, {3: 0x1002, 12: 0x100C})
        self.assertEqual(lookups, {3: 0x1006, 12: 0x1010})

    def test_cursor_tracking_fails_closed_when_signed_lookup_is_missing(self):
        rows = [
            (0x1000, "addq.l", "#2, a3"),
            (0x1002, "move.b", "(a3)+, d0"),
            (0x1004, "move.w", "(a1, d0.w * 2), (a2)+"),
            (0x1008, "addq.l", "#8, a3"),
            (0x100A, "move.b", "(a3)+, d0"),
            (0x100C, "ext.w", "d0"),
            (0x100E, "move.w", "(a1, d0.w * 2), (a2)+"),
        ]
        with self.assertRaises(AUDIT.AuditStop) as caught:
            AUDIT.trace_tag_fields(rows, 0x1000)
        self.assertEqual(caught.exception.reason_code, "SIGNED_LOOKUP_LINK_MISSING")

    def test_cursor_tracking_rejects_ambiguous_source_reads(self):
        rows = [
            (0x1000, "addq.l", "#2, a3"),
            (0x1002, "move.b", "(a3)+, d0"),
            (0x1004, "ext.w", "d0"),
            (0x1006, "move.w", "(a1, d0.w * 2), (a2)+"),
            (0x1008, "addq.l", "#8, a3"),
            (0x100A, "move.b", "(a3)+, d0"),
            (0x100C, "ext.w", "d0"),
            (0x100E, "move.w", "(a1, d0.w * 2), (a2)+"),
            (0x1010, "addq.l", "#-1, a3"),
            (0x1012, "move.b", "(a3)+, d0"),
            (0x1014, "ext.w", "d0"),
            (0x1016, "move.w", "(a1, d0.w * 2), (a2)+"),
        ]
        with self.assertRaises(AUDIT.AuditStop) as caught:
            AUDIT.trace_tag_fields(rows, 0x1000)
        self.assertEqual(caught.exception.reason_code, "TAG_READS_NOT_UNIQUE")


if __name__ == "__main__":
    unittest.main()
