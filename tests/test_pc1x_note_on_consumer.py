from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import cpu32_layer_replay as replay
from tools.pc1x_discovery import pc1x_note_on_consumer as note


RAM = 0x20000
REGIONS = ((RAM, RAM + 0x100),)


class NoteOnConsumerTests(unittest.TestCase):
    def test_full_extension_pc_relative_index_is_signed_and_uses_extension_pc(self):
        # MOVE.W ([PC + long displacement + D1.W * 2]),$18(A3).
        # All values and instructions here are synthetic.
        image = fixture({0x40: "377b1330 ffffffe0 0018 4e75",
                         0x20: "1357", 0x28: "2468"})
        for index, expected in ((-1, 0x1357), (3, 0x2468)):
            with self.subTest(index=index):
                run = replay.Replay(image, REGIONS, {replay.A3: RAM, replay.D0 + 1: index & 0xffff})
                run.run(BASE + 0x40, lambda _, site: site == BASE + 0x4a)
                self.assertEqual(run.load(RAM + 0x18, 2), expected)
        unknown = replay.Replay(image, REGIONS, {replay.A3: RAM})
        with self.assertRaisesRegex(replay.ReplayStop, "unknown register"):
            unknown.run(BASE + 0x40, lambda *_: False)
        indirect = fixture({0: "377b1331 00000020 0018 4e75"})
        run = replay.Replay(indirect, REGIONS, {replay.A3: RAM, replay.D0 + 1: 1})
        with self.assertRaisesRegex(replay.ReplayStop, "unsupported effective address"):
            run.run(BASE, lambda *_: False)
        self.assertNotIn(RAM + 0x18, run.memory)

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
        other = state.store(RAM + 2, 2, 0xfffe)
        self.assertFalse(note.word_consumed(state, reads, other, evidence))
        unrelated = replay.Replay(image, REGIONS).store(RAM, 2, 0xfffe)
        self.assertEqual(unrelated.writer, expected.writer)
        self.assertFalse(note.word_consumed(state, reads, unrelated, evidence))

    def test_compiler_word_retains_both_last_writers_across_the_phase_boundary(self):
        image = fixture({0: "305b 41e8002a 4e75"})
        compiled = replay.Replay(image, REGIONS)
        origin = compiled.store(RAM, 2, 0xfffe)
        cases = (
            ("untouched", RAM, (), True),
            ("identical full overwrite", RAM, ((RAM, 2, 0xfffe),), False),
            ("identical high byte overwrite", RAM, ((RAM, 1, 0xff),), False),
            ("identical low byte overwrite", RAM, ((RAM + 1, 1, 0xfe),), False),
            ("partial write then restore", RAM, ((RAM + 1, 1, 1), (RAM + 1, 1, 0xfe)), False),
            ("same word in a different cell", RAM + 4, ((RAM + 4, 2, 0xfffe),), False),
            ("adjacent word", RAM, ((RAM + 2, 2, 0xfffe),), True),
        )
        evidence = {"callback": {"signed_offset": 42}}
        for label, cell, patches, accepted in cases:
            with self.subTest(label=label):
                run = compiled.fork(registers={replay.A3: cell})
                for address, width, value in patches:
                    run.store(address, width, value)
                run.accesses.clear()
                run.run(BASE, lambda _, site: site == BASE + 6)
                self.assertEqual(run.read_register(replay.A0), 40)
                reads = [a for a in run.accesses if a.site == BASE]
                self.assertEqual(note.numeric_word_match(run, reads, origin, evidence), cell == RAM)
                self.assertEqual(note.word_consumed(run, reads, origin, evidence), accepted)

    def test_runtime_instruction_overwrite_revokes_the_compiler_store_identity(self):
        # MOVE.W #$fffe,(A3) writes exactly the value that MOVEA.W reads next.
        image = fixture({0: "36bcfffe 305b 41e8002a 4e75"})
        compiled = replay.Replay(image, REGIONS)
        origin = compiled.store(RAM, 2, 0xfffe)
        run = compiled.fork(registers={replay.A3: RAM})
        run.run(BASE, lambda _, site: site == BASE + 10)
        reads = [a for a in run.accesses if a.kind == "read"]
        evidence = {"callback": {"signed_offset": 42}}
        self.assertTrue(note.numeric_word_match(run, reads, origin, evidence))
        self.assertFalse(note.word_consumed(run, reads, origin, evidence))

    def test_unknown_branch_flags_stop_without_assuming_zero(self):
        for code, at in (("6702 7001 4e75", BASE), ("1001 6702 7001 4e75", BASE + 2)):
            with self.subTest(code=code):
                run = replay.Replay(fixture({0: code}), REGIONS)
                with self.assertRaisesRegex(replay.ReplayStop, "unknown branch flags") as failure:
                    run.run(BASE, lambda *_: False)
                self.assertEqual(failure.exception.site, at)

    def test_unknown_address_and_index_registers_stop_before_memory_access(self):
        for code, register in (("3010 4e75", replay.A0), ("303b000e 4e75", replay.D0)):
            run = replay.Replay(fixture({0: code}), REGIONS)
            with self.subTest(code=code), self.assertRaisesRegex(replay.ReplayStop, "unknown register") as failure:
                run.run(BASE, lambda *_: False)
            self.assertEqual((failure.exception.site, failure.exception.target), (BASE, register))
            self.assertFalse(run.accesses)

    def test_byte_extension_proves_a_word_without_fabricating_high_register_bits(self):
        run = replay.Replay(fixture({0: "103c00fe 4880 4e75"}), REGIONS)
        run.run(BASE, lambda _, site: site == BASE + 6)
        self.assertEqual(run.read_register(replay.D0, 2), 0xfffe)
        with self.assertRaisesRegex(replay.ReplayStop, "unknown register"):
            run.read_register(replay.D0, 4)

    def test_logical_mask_proves_only_the_bits_it_forces(self):
        for and_mask, accepted in (("0003", True), ("0103", False)):
            with self.subTest(mask=and_mask):
                run = replay.Replay(fixture({0: "103c00fe 0240" + and_mask + " 4e75"}), REGIONS)
                run.run(BASE, lambda _, site: site == BASE + 8)
                if accepted:
                    self.assertEqual(run.read_register(replay.D0, 2), 2)
                else:
                    with self.assertRaisesRegex(replay.ReplayStop, "unknown register"):
                        run.read_register(replay.D0, 2)

    def test_dynamic_bit_index_uses_only_the_architecturally_relevant_bits(self):
        run = replay.Replay(fixture({0: "103c0000 7201 0101 4e75"}), REGIONS)
        run.run(BASE, lambda _, site: site == BASE + 8)
        self.assertFalse(run.condition("beq"))
        unknown = replay.Replay(fixture({0: "7201 0101 4e75"}), REGIONS)
        with self.assertRaisesRegex(replay.ReplayStop, "unknown bit index"):
            unknown.run(BASE, lambda *_: False)

    def test_full_width_address_self_subtraction_clears_unknown_register_without_defining_flags(self):
        run = replay.Replay(fixture({0: "93c9 4e75"}), REGIONS)
        run.run(BASE, lambda _, site: site == BASE + 2)
        self.assertEqual(run.read_register(replay.A1), 0)
        with self.assertRaisesRegex(replay.ReplayStop, "unknown branch flags"):
            run.condition("beq")
        short = replay.Replay(fixture({0: "92c9 4e75"}), REGIONS)
        with self.assertRaisesRegex(replay.ReplayStop, "unknown register"):
            short.run(BASE, lambda *_: False)

    def test_shifted_root_control_requires_the_patched_read_and_transfer(self):
        compiled = replay.Replay(fixture({}), REGIONS)
        store = compiled.store(RAM, 2, 0)
        target, root = BASE + 0x80, RAM + 12
        binding = dict(runtime_root_load=BASE, runtime_stream_fetch=BASE + 4, runtime_dispatch=BASE + 6)
        evidence = dict(runtime_object_binding=binding)
        stop = replay.ReplayStop("uninitialized scratch read", target, RAM)
        self.assertEqual(note.note_control_outcome("shifted_root", stop, None, (), store, evidence, root, 0),
                         "inconclusive")
        stop = replay.ReplayStop("unresolved transfer or unsupported decode", target)
        stop.accesses = (replay.Access(BASE, "read", root, 4, note.STREAM + 2, replay.mask(4)),
                         replay.Access(BASE + 4, "read", note.STREAM + 2, 4, target, replay.mask(4)))
        self.assertEqual(note.note_control_outcome("shifted_root", stop, None, (), store, evidence, root, 0),
                         "inconclusive")
        stop.transfers = ((BASE + 6, "jsr", target),)
        self.assertEqual(note.note_control_outcome("shifted_root", stop, None, (), store, evidence, root, 0),
                         "rejected")

    def test_private_cli_refuses_checkout_destinations_and_never_overwrites_inputs(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            checkout = root / "checkout"
            checkout.mkdir()
            (checkout / ".git").write_text("gitdir: test-worktree")
            archive, provenance, mapping, existing = (root / name for name in ("input.zip", "prov.json",
                                                                                "map.json", "old.json"))
            for protected in (archive, provenance, mapping, existing):
                protected.write_bytes(b"keep")
            command = [sys.executable, "-m", "tools.pc1x_discovery.pc1x_note_on_consumer", str(archive),
                       str(provenance), str(mapping), "--local-output"]
            for destination, diagnostic in ((checkout / "new.json", "outside Git"), (archive, "differ from input"),
                                             (provenance, "differ from input"), (existing, "new file")):
                result = subprocess.run(command + [str(destination)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertIn(diagnostic, result.stderr)
            self.assertFalse((checkout / "new.json").exists())
            for protected in (archive, provenance, mapping, existing):
                self.assertEqual(protected.read_bytes(), b"keep")

    def test_private_cli_rejects_a_symlinked_parent_inside_git(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            checkout = root / "checkout"
            checkout.mkdir()
            (checkout / ".git").mkdir()
            alias = root / "alias"
            try:
                alias.symlink_to(checkout, target_is_directory=True)
            except (NotImplementedError, OSError) as exc:
                self.skipTest(f"symlinks unavailable: {exc}")
            command = [sys.executable, "-m", "tools.pc1x_discovery.pc1x_note_on_consumer",
                       str(root / "input.zip"), str(root / "prov.json"), str(root / "map.json"),
                       "--local-output", str(alias / "new.json")]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("outside Git", result.stderr)
            self.assertFalse((checkout / "new.json").exists())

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
