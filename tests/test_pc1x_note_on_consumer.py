import unittest

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import cpu32_layer_replay as replay
from tools.pc1x_discovery import pc1x_note_on_consumer as note


RAM = 0x20000
REGIONS = ((RAM, RAM + 0x100),)


class NoteOnConsumerTests(unittest.TestCase):
    def test_consumer_extends_word_and_anchors_the_exact_cell(self):
        image = fixture({0: "305b 41e8002a 4e75"})
        state = replay.Replay(image, REGIONS, {replay.A3: RAM})
        state.store(RAM, 2, 0xfffe)
        expected = state.accesses[-1]
        state.run(BASE, lambda _, site: site == BASE + 6)
        reads = [access for access in state.accesses if access.kind == "read"]
        self.assertEqual(state.registers[replay.A0], 40)
        self.assertEqual(state.registers[replay.A3], RAM + 2)
        evidence = {"callback": {"signed_offset": 42}}
        self.assertTrue(note.word_consumed(state, reads, expected, evidence))
        self.assertFalse(note.word_consumed(state, reads, replay.Access(0, "write", RAM + 2, 2, 0xfffe), evidence))

    def test_postincrement_compare_takes_the_signed_reject_edge(self):
        # cmpi.b #16,(a3)+; blt reject; moveq #1,d0; bra done; reject: moveq #0,d0
        image = fixture({0: "0c1b0010 6d04 7001 6002 7000 4e75"})
        for wire, expected in ((0x8a, 0), (0x20, 1)):
            with self.subTest(wire=wire):
                state = replay.Replay(image, REGIONS, {replay.A3: RAM})
                state.store(RAM, 1, wire)
                state.run(BASE, lambda _, site: site == BASE + 12)
                self.assertEqual(state.registers[replay.D0], expected)
                self.assertEqual(state.registers[replay.A3], RAM + 1)

    def test_replay_keeps_image_read_only_and_stops_at_unknown_memory(self):
        image = fixture({0: "305b 4e75"})
        state = replay.Replay(image, REGIONS, {replay.A3: RAM})
        with self.assertRaisesRegex(replay.ReplayStop, "outside scratch"):
            state.store(BASE, 1, 0)
        with self.assertRaisesRegex(replay.ReplayStop, "uninitialized scratch read") as failure:
            state.run(BASE, lambda *_: False)
        self.assertEqual((failure.exception.site, failure.exception.target), (BASE, RAM))

    def test_unknown_indirect_destination_terminates_the_replay(self):
        image = fixture({0: "205b 4ed0"})
        state = replay.Replay(image, REGIONS, {replay.A3: RAM})
        state.store(RAM, 4, RAM + 2)
        with self.assertRaisesRegex(replay.ReplayStop, "unresolved transfer") as failure:
            state.run(BASE, lambda *_: False)
        self.assertEqual(failure.exception.site, RAM + 2)
        self.assertEqual(state.transfers[-1], (BASE + 2, "jmp", RAM + 2))

    def test_movem_uses_ordered_register_fields_in_scratch(self):
        image = fixture({0: "48ec0c000012 4e75"})
        state = replay.Replay(image, REGIONS, {replay.A4: RAM, replay.A2: 0x11223344, replay.A3: 0x55667788})
        state.run(BASE, lambda _, site: site == BASE + 6)
        self.assertEqual(state.load(RAM + 0x12, 4), 0x11223344)
        self.assertEqual(state.load(RAM + 0x16, 4), 0x55667788)

    def test_pc_relative_word_index_reads_the_pinned_image(self):
        image = fixture({0: "303b000e 4e75", 0x12: "5aa5"})
        state = replay.Replay(image, REGIONS, {replay.D0: 2})
        state.run(BASE, lambda _, site: site == BASE + 4)
        self.assertEqual(state.registers[replay.D0], 0x5aa5)
        self.assertEqual(state.accesses[-1].address, BASE + 0x12)

    def test_adjusted_continuation_must_consume_pointer_from_the_same_stream(self):
        code = {0x08: "4efa0036", 0x0c: "4efa0042", 0x28: "4efa0036", 0x2c: "4efa0032",
                0x40: "508a205b4ee8fff8", 0x50: "508a205b4ee8fffc", 0x60: "4e75"}
        evidence = {"continuation": BASE + 0x10, "conversion": {"callback": BASE + 0x30}}
        rows = note.continuation_variants(fixture(code), evidence)
        self.assertEqual([(row["adjustment"], row["stream_bytes"]) for row in rows], [(-8, 4), (-4, 4)])
        code[0x50] = "508a205c4ee8fffc"
        with self.assertRaisesRegex(ValueError, "changes the projected cursor"):
            note.continuation_variants(fixture(code), evidence)


if __name__ == "__main__":
    unittest.main()
