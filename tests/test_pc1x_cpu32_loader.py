import unittest

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import cpu32_loader_audit as audit
from tools.pc1x_discovery import cpu32_loader_model as model
from tools.pc1x_discovery import cpu32_tag_frontier as tags
from tools.pc1x_discovery import cpu32_trace as cpu

DIRECTORY = (
    "206d0010 5088 302f0004 9058 6d20 b058 6e1c 20300400 6716 "
    "2040 5088 302f0006 9058 6d0a b058 6e06 20300400 4e75 7000 4e75"
)
PAYLOAD = "226f0004 2009 670e 41e90004 2008 7200 32290004 d081 4e75"


def toy_record(tag, number, name, size, bad_offset=False):
    text = name + b"\0"
    text += b"\0" if len(text) % 2 else b""
    pointer = 2 if bad_offset else len(text) + 2
    header = bytes((tag, number)) + size.to_bytes(2, "big") + pointer.to_bytes(2, "big")
    return (header + text).ljust(size, b"x")


class Cpu32LoaderTests(unittest.TestCase):
    def test_two_level_lookup_rejects_empty_and_out_of_range_slots(self):
        image = fixture({0: DIRECTORY})
        routine = cpu.walk(image, BASE)
        self.assertEqual(audit._directory_shape(routine), (16, 8))
        self.assertEqual(model.directory_probe(image, routine, 16, 8),
                         dict(cases=50, successful=50, populated_routes=4, rejected_or_empty_routes=46))

    def test_wrong_pointer_stride_does_not_match_lookup(self):
        image = fixture({0: DIRECTORY.replace("20300400", "20300200", 1)})
        self.assertIsNone(audit._directory_shape(cpu.walk(image, BASE)))

    def test_payload_projection_reads_unsigned_word_and_handles_null(self):
        image = fixture({0: PAYLOAD})
        routine = cpu.walk(image, BASE)
        self.assertEqual(audit._payload_shape(routine), 4)
        self.assertEqual(model.payload_probe(image, routine, 4), dict(cases=10, successful=10, high_word_cases=2))

    def test_object_header_replay_covers_reserved_record_and_detects_bad_pointer(self):
        parts = {
            0x00: "226f0004 4240 1011 e440 06400060 4e75",
            0x20: "226f0004 4240 1011 02400003 e148 4241 12290001 d041 4e75",
            0x40: "226f0004 30290002 5240 08800000 4e75",
            0x60: PAYLOAD,
        }
        for mismatch in (False, True):
            with self.subTest(mismatch=mismatch):
                records = (toy_record(0xb0, 1, b"Ax", 14), toy_record(0xb0, 2, b"Bcd", 16, mismatch),
                           toy_record(0xb1, 1, b"Ef", 12))
                image = fixture(parts | {0x98: b"".join(records)})
                routines = {BASE + offset: cpu.walk(image, BASE + offset) for offset in parts}
                dataset = {"records": [{"partition": "discovery"}, {"partition": "holdout"}]}
                summary, rows = audit.factory_header_replay(
                    image, routines, dataset, (BASE + 0x98, BASE + 0xb6), [1],
                    dict(type=BASE, id=BASE + 0x20, length=BASE + 0x40), BASE + 0x60,
                )
                self.assertEqual(summary["normalized_common_type"], 140)
                self.assertEqual(summary["id_matches"], 3)
                self.assertEqual(rows[2]["decoded"]["id"], 257)
                self.assertEqual(summary["full_agreement_by_partition"]["holdout"], int(not mismatch))
                self.assertEqual(summary["name_aligned_payload_matches"], 3 - int(mismatch))

    def test_returned_pointer_reaches_reader_as_longword(self):
        image = fixture({0: "6100003e 2f00 61000058 4e75", 0x40: "4e75", 0x60: "4e75"})
        routine = cpu.walk(image, BASE)
        for sample in (BASE + 0x7a, BASE + 0x95, BASE + 0xb0):
            self.assertEqual(audit._forward_to_reader(image, routine, BASE, BASE + 0x60, sample), BASE + 6)
        self.assertIsNone(audit._forward_to_reader(image, routine, BASE, BASE + 0x64, BASE + 0x80))

    def test_bootstrap_projection_checks_both_counted_copy_loops(self):
        copy = (
            "43f900010090 203c00000010 20c9 5489 5980 66f8 "
            "43f9000100a0 203c00000018 20c9 5489 5980 6ef8 2a48 4e75"
        )
        image = fixture({0: copy})
        routine = cpu.walk(image, BASE)
        loops = tags.boot_vectors(image, routine.nodes)
        self.assertEqual([loop["pointer_count"] for loop in loops], [4, 6])
        dispatch = dict(first_slot=-12, stride=4, slots=3, target_adjustment=-4)
        self.assertEqual(tags.projected_slots(loops, dispatch), {0: BASE + 0xa2, 1: BASE + 0xa4, 2: BASE + 0xa6})
        with self.assertRaises(ValueError):
            tags.projected_slots(loops, dict(dispatch, first_slot=-44))

    def test_diagnostic_requires_status_and_control_at_same_address(self):
        root = "6100003e 5247 0c470005 6df4 0c470005 660a 487900010090 61000036 4e75"
        status = "3239000f0000 0801000f 4e75"
        control = "227c000f0000 3211 0881000c 08c1000c 3281 4e75"
        for altered in (False, True):
            with self.subTest(altered=altered):
                image = fixture({0: root, 0x40: status, 0x50: control.replace("000f0000", "000e0000") if altered else control})
                routines = {BASE + offset: cpu.walk(image, BASE + offset) for offset in (0, 0x40, 0x50)}
                if altered:
                    with self.assertRaisesRegex(ValueError, "shared status/control"):
                        audit.diagnostic_poll(image, routines[BASE], routines, [{"site": BASE + 18}])
                else:
                    result = audit.diagnostic_poll(image, routines[BASE], routines, [{"site": BASE + 18}])
                    self.assertEqual((result["status_bit"], result["control_bit"], result["counter_limit"]), (15, 12, 5))


if __name__ == "__main__":
    unittest.main()
