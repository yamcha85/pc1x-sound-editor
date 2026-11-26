import unittest

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import cpu32_layer_replay as cpu
from tools.pc1x_discovery import pc1x_d0_frontier as frontier


class D0FrontierTests(unittest.TestCase):
    def example(self, value, *, threshold=100):
        image = fixture({0: "90d9 c188 4a80 6d02 4e75 4e75", 0x30: threshold.to_bytes(2, "big", signed=True)})
        return image, cpu.Replay(image, (), {cpu.D0: value, cpu.A0: value, cpu.A1: BASE + 0x30})

    def test_signed_residual_drives_the_actual_less_than_edge(self):
        for value, threshold, expected in ((99, 100, -1), (100, 100, 0), (99, -1, 100)):
            with self.subTest(value=value, threshold=threshold):
                image, run = self.example(value, threshold=threshold)
                result = frontier.threshold(image, run, BASE)
                self.assertEqual(result["state"], "verified")
                self.assertEqual(result["difference"], expected)
                self.assertEqual(result["branch"], BASE + (10 if expected < 0 else 8))

    def test_equal_value_with_a_different_writer_and_unknown_value_fail(self):
        image, run = self.example(99)
        self.assertEqual(frontier.threshold(image, run, BASE, control="equal")["state"], "wrong D0 origin")
        self.assertEqual(frontier.threshold(image, run, BASE, control="unknown")["state"], "unknown branch flags")
        self.assertEqual(run.read_register(cpu.D0), 99)

    def test_same_number_in_scratch_does_not_count_as_the_image_threshold(self):
        image, run = self.example(99)
        scratch = BASE + 0x1000
        run = cpu.Replay(image, ((scratch, scratch + 16),), {cpu.D0: 99, cpu.A0: 99, cpu.A1: scratch})
        run.store(scratch, 2, 100)
        self.assertEqual(frontier.threshold(image, run, BASE)["state"], "threshold not rooted in image")
