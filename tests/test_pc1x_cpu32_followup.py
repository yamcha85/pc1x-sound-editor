import unittest

from capstone import m68k as m

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import cpu32_arguments as args
from tools.pc1x_discovery import cpu32_followup as followup
from tools.pc1x_discovery import cpu32_objects as objects
from tools.pc1x_discovery import cpu32_trace as cpu

SETTER = "322f0006 0c410007 6f04 7207 6008 0c410002 6c02 7202 4a6f0004 6d0c 0c6f00020004 6c04 3b410008 4e75"


class Cpu32FollowupTests(unittest.TestCase):
    def test_leaf_store_and_getter_share_the_word_slot(self):
        image = fixture({0: "3b6f00060008 4e75", 0x20: "302d0008 4e75"})
        routines = {address: cpu.walk(image, address) for address in (BASE, BASE + 0x20)}
        calls = [
            objects.ConditionalCall(1, 111, 3, 11, BASE),
            objects.ConditionalCall(1, 112, 4, 12, BASE + 0x20),
        ]
        profiles, pairs, _ = followup.trace_methods(image, routines, calls, (BASE + 0xa0, BASE + 0xb0))
        self.assertEqual(profiles[BASE]["argument_offsets"], (6,))
        self.assertEqual(profiles[BASE + 0x20]["argument_offsets"], ())
        self.assertEqual(pairs, [dict(header=1, setter=BASE, getter=BASE + 0x20, slot=(8, 2))])

    def test_wrapper_tracks_offsets_after_each_word_push(self):
        image = fixture({0: "204f 3f280006 204f 3f280006 61000012 4e75", 0x20: SETTER})
        routines = {address: cpu.walk(image, address) for address in (BASE, BASE + 0x20)}
        pc, helper, arguments = args.first_call_arguments(image, routines[BASE], 2)
        self.assertEqual((pc, helper), (BASE + 12, BASE + 0x20))
        self.assertEqual([word.source for word in arguments],
                         [args.Address("entry_stack", 4), args.Address("entry_stack", 6)])
        result = followup._method(image, routines[BASE], routines)
        self.assertEqual(result["kind"], "forward_to_guarded_setter")
        self.assertEqual(result["guard"]["selector_range"], [0, 1])
        self.assertEqual(result["guard"]["clamped_word_range"], [2, 7])
        self.assertTrue(result["guard"]["results_match_guarded_clamp"])

    def test_signed_comparisons_clamp_and_reject_outside_selector_bounds(self):
        image = fixture({0: SETTER})
        routine = cpu.walk(image, BASE)
        for selector, value, expected in [(0, -32768, 2), (1, 32767, 7), (1, 5, 5),
                                          (-1, 5, None), (2, 5, None)]:
            with self.subTest(selector=selector, value=value):
                result = args.leaf(image, routine, {4: selector, 6: value})
                stored = result.global_writes.get((8, 2))
                self.assertEqual(stored.value if stored else None, expected)
        with self.assertRaises(args.UnsupportedPath):
            args.leaf(image, routine, {4: 0})

    def test_relay_copies_both_new_and_prior_state_through_the_getter(self):
        parts = {
            0: "204f 3f280006 204f 3f280006 61000032 6100006e 3f00 61000078 4e75",
            0x40: SETTER,
            0x80: "302d0008 4e75",
            0x90: "3b6f0004000a 4e75",
        }
        for getter_slot, expected_cases in (("0008", 24), ("000c", None)):
            with self.subTest(slot=getter_slot):
                image = fixture(parts | {0x80: f"302d{getter_slot} 4e75"})
                routines = {BASE + offset: cpu.walk(image, BASE + offset) for offset in (0, 0x40, 0x80, 0x90)}
                profile = followup._method(image, routines[BASE], routines)
                if expected_cases is None:
                    self.assertIsNone(profile["relay"])
                else:
                    self.assertEqual(profile["relay"]["second_state_word"], (10, 2))
                    self.assertEqual(profile["relay"]["boundary_cases"], expected_cases)

    def test_caller_slice_distinguishes_stack_word_from_unresolved_register(self):
        image = fixture({0: "48e78000 3f07 204f 3f280006 4e91 4e75"})
        routine = cpu.walk(image, BASE)
        first, second = args.caller_arguments(image, routine, BASE + 12, 2)
        self.assertEqual(first.source, args.Address("entry_stack", 0))
        self.assertEqual(second.source, args.Address("incoming_register", m.M68K_REG_D7))

    def test_subword_write_does_not_make_old_longword_provenance_valid(self):
        image = fixture({})
        frame = args.Frame(image)
        initial = args.Address("entry_stack", 4)
        frame.write(initial, 4, args.Word(initial, 4, 0x12345678))
        frame.write(args.Address("entry_stack", 6), 2, None)
        self.assertIsNone(frame.read(initial, 4))

    def test_descriptor_alternates_stay_within_their_own_regions(self):
        raw = bytes(range(48))
        image = fixture({0: "41f9 00010070 4e75", 0x30: raw, 0x70: raw, 0xb0: raw[:16]})
        starts = cpu.walk(image, BASE).nodes
        summary, detail = followup.alternate_dsp_anchors(
            image, (BASE + 0x30, BASE + 0x68), (BASE + 0x30, BASE + 0xa0), [BASE + 0x30],
            [raw + b"\xff"], starts,
        )
        self.assertEqual(summary["copies_by_region"], dict(before_primary=0, adjacent_factory_data=1, after_factory_data=0))
        self.assertEqual(summary["duplicated_full_program_records"], 0)
        self.assertEqual(detail["references"], [(BASE, BASE + 0x70)])


if __name__ == "__main__":
    unittest.main()
