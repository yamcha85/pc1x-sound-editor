import unittest

from tests.test_pc1x_cpu32_audit import BASE, fixture
from tools.pc1x_discovery import cpu32_layer_replay as cpu
from tools.pc1x_discovery import pc1x_table_selection as table


class TableSelectionTests(unittest.TestCase):
    def test_signed_division_packs_signed_remainder_and_quotient(self):
        for dividend, divisor, packed in ((-9, 4, 0xfffffffe), (9, -4, 0x0001fffe), (-9, -4, 0xffff0002)):
            with self.subTest(dividend=dividend, divisor=divisor):
                image = fixture({0: "81d9 4e75", 0x30: divisor.to_bytes(2, "big", signed=True)})
                run = cpu.Replay(image, (), {cpu.D0: dividend, cpu.A1: BASE + 0x30})
                run.step(image.decode(BASE))
                self.assertEqual(run.read_register(cpu.D0), packed)
                self.assertEqual(run.read_register(cpu.A1), BASE + 0x32)

    def test_signed_division_fails_closed_for_zero_and_quotient_overflow(self):
        for divisor, reason in ((0, "division by zero"), (1, "division overflow")):
            image = fixture({0: "81d9 4e75", 0x30: divisor.to_bytes(2, "big")})
            run = cpu.Replay(image, (), {cpu.D0: 32768, cpu.A1: BASE + 0x30})
            with self.assertRaisesRegex(cpu.ReplayStop, reason):
                run.step(image.decode(BASE))

    def replay(self, residual, selector=0, *, control=None, size=0x35):
        image = fixture({
            0: "81d9 b059 6e30 c1d9 4241 122c004d d241 d2c1 d2d1 d3c0",
            0x50: "0000 0004 0002 0003 0018 001a",
        })
        scratch = BASE + 0x1000
        run = cpu.Replay(image, ((scratch, scratch + 0x100),),
                         {cpu.D0: residual, cpu.A1: BASE + 0x52, cpu.A4: scratch})
        run.store(scratch + 0x4d, 1, selector)
        threshold = dict(branch=BASE, difference=residual, threshold_address=BASE + 0x50)
        records = [dict(address=BASE + 0x50, size=size, family=901)]
        return table.replay_coordinate(image, run, threshold, records, control=control)

    def test_residual_moves_coordinate_and_selector_moves_base(self):
        zero, step, selector = (self.replay(residual, choice) for residual, choice in ((1, 0), (4, 0), (4, 1)))
        for row in (zero, step, selector):
            self.assertEqual(row["state"], "verified")
        self.assertEqual(zero["base"], step["base"])
        self.assertEqual(step["coordinate"] - zero["coordinate"], 3)
        self.assertNotEqual(selector["base"], step["base"])
        self.assertEqual(selector["displacement"], step["displacement"])

    def test_rejects_origin_substitution_unknown_residual_and_unbounded_coordinates(self):
        self.assertEqual(self.replay(4, control="equal")["state"], "wrong D0 origin")
        self.assertEqual(self.replay(4, control="unknown")["state"], "unknown residual")
        self.assertEqual(self.replay(13)["state"], "quotient exceeds bound")
        self.assertEqual(self.replay(4, size=0x22)["state"], "unverified coordinate or bounds")
