from types import SimpleNamespace
import unittest

from capstone import m68k as m
from tools.pc1x_discovery import cpu32_memory as memory, cpu32_trace as cpu
from tools.pc1x_discovery.frq_indirect_probe import assess_read, probe_model, safe_origins


class FrqIndirectProbeTests(unittest.TestCase):
    def test_retry_resolves_offset_only_from_pinned_data(self):
        # MOVEA.L #base,A0; MOVE.W (slot).L,D0; ADDA.W D0,A0; MOVE.W (A0),D1.
        raw = bytearray(128)
        program = bytes.fromhex("207c00010020303900010030d0c032104e75")
        raw[:len(program)] = program
        raw[48:50] = (32).to_bytes(2, "big")
        image = cpu.Image(bytes(raw), 65536)
        routine = cpu.walk(image, 65536)
        for regions, expected in (([(65584, 65586)], 1), ([], 0)):
            summary, candidates = probe_model(
                image, {routine.entry: routine}, routine.nodes, regions, 65600, 65632, retry=True)
            self.assertEqual(summary["resolved_word_reads"], expected)
            if expected:
                self.assertEqual(candidates[0]["prior_reads"][0]["width"], 2)

    def test_synthetic_cpu_graph_resolves_indirect_word(self):
        # MOVEA.L #table,A0; MOVEQ #2,D0; MOVE.W (A0,D0.W*2),D1.
        raw = bytes.fromhex("207c000100407002323002004e75") + bytes(128)
        image = cpu.Image(raw, 65536)
        routine = cpu.walk(image, 65536)
        summary, candidates = probe_model(image, {routine.entry: routine}, routine.nodes, [], 65600, 65632)
        self.assertEqual(summary["resolved_word_reads"], 1)
        self.assertEqual((candidates[0]["index"], candidates[0]["scale"], candidates[0]["width"]), (2, 2, 2))

    def test_synthetic_cpu_graph_clobber_blocks_indirect_word(self):
        raw = bytes.fromhex("207c000100407002207c00000000323002004e75") + bytes(128)
        image = cpu.Image(raw, 65536)
        routine = cpu.walk(image, 65536)
        summary, candidates = probe_model(image, {routine.entry: routine}, routine.nodes, [], 65600, 65632)
        self.assertEqual(summary["resolved_word_reads"], 0)
        self.assertEqual(candidates, [])

    def test_resolved_word_and_invalid_provenance(self):
        self.assertEqual(assess_read(100, 2, 2, 4, 2, 100, 120), "resolved")
        self.assertEqual(assess_read(100, 2, 2, 4, 2, 100, 120, origin=False), "unknown")
        self.assertEqual(assess_read(100, 2, 2, 4, 2, 100, 120, clobber=True), "unknown")
        self.assertEqual(assess_read(100, 2, 2, 4, 2, 100, 120, merge=True), "unknown")

    def test_wrong_base_displacement_and_bounds(self):
        self.assertEqual(assess_read(90, 0, 1, 0, 2, 100, 120), "outside")
        self.assertEqual(assess_read(90, 0, 1, 10, 2, 100, 120), "resolved")
        self.assertEqual(assess_read(100, 10, 2, 0, 2, 100, 120), "outside")
        self.assertEqual(assess_read(100, None, 2, 0, 2, 100, 120), "unknown")
        self.assertEqual(assess_read(100, 0, 2, 0, 4, 100, 120), "unknown")

    def test_raw_pointer_without_consumer_is_not_a_read(self):
        image = cpu.Image(bytes.fromhex("00010020") + bytes(60), 65536)
        summary, candidates = probe_model(image, {}, {}, [(65536, 65540)], 65568, 65572)
        self.assertEqual(summary["raw_aligned_candidates"], 1)
        self.assertEqual(summary["candidate_slots_in_known_data"], 1)
        self.assertEqual(summary["decoded_known_data_slot_readers"], 0)
        self.assertEqual(summary["resolved_word_reads"], 0)
        self.assertEqual(candidates, [])

    def test_register_clobber_and_merge_lose_base(self):
        image = cpu.Image(bytes.fromhex("207c00010020207c000000004e75") + bytes(32), 65536)
        first, second = image.decode(65536), image.decode(65542)
        self.assertEqual(safe_origins(image, [first], [])[m.M68K_REG_A0].value, 65568)
        self.assertEqual(safe_origins(image, [first, second], [])[m.M68K_REG_A0].value, 0)
        fake = SimpleNamespace(entry=65536, nodes={})
        history = list(memory.linear_history(fake, 65548, {65548: {65540, 65542}}))
        self.assertEqual(history, [])
        self.assertEqual(safe_origins(image, history, {}), {})


if __name__ == "__main__":
    unittest.main()
