import unittest
from pathlib import Path

from tools.decode_pc1x_fx_observed import decode

ROOT = Path(__file__).resolve().parents[1]


class ObservedFxTest(unittest.TestCase):
    def setUp(self):
        self.context = dict(program="Solar Lead", slot="User 001",
                            effect="FX-B 18 Sax Chamber", os_reported="1.01",
                            provenance="historical panel session", restore_exact=True)
        self.identifier = "fxb_sax_chamber_reverb_time"

    def test_only_observed_points_receive_labels(self):
        for value, label in ((5, "1.0 s"), (14, "1.9 s"), (20, "3.0 s"), (27, "5.0 s")):
            self.assertEqual(decode(self.identifier, value, self.context)["label"], label)
        self.assertEqual(decode(self.identifier, 15, self.context)["status"], "unverified")
        self.assertFalse(decode(self.identifier, 14, self.context)["editing_authorized"])

    def test_context_and_restore_fail_closed(self):
        for field, value in (("program", "Other"), ("slot", "Other"), ("effect", "Other"),
                             ("os_reported", "UNKNOWN"), ("provenance", ""), ("restore_exact", False)):
            context = dict(self.context, **{field: value})
            result = decode(self.identifier, 14, context)
            self.assertEqual((result["raw"], result["status"], result["label"]), (14, "unverified", None))
        self.assertEqual(decode("unknown", 14, self.context)["status"], "unverified")
        with self.assertRaises(ValueError):
            decode(self.identifier, True, self.context)

    def test_chorus_requires_its_own_effect_context(self):
        context = dict(self.context, effect="FX-A 200 Basic Chorus Delay")
        for value in (0, 50, 100):
            self.assertEqual(decode("fxa_basic_chorus_delay_mix_chorus", value, context)["label"], f"{value}%")
        self.assertEqual(decode("fxa_basic_chorus_delay_mix_chorus", 14, context)["status"], "unverified")

    def test_scoped_selector_uses_big_endian_numeric_points(self):
        context = dict(self.context, effect="FX-A selection")
        for value, label in ((102, "4-Tap Delay"), (200, "Basic Chorus Delay"), (335, "Synth Distortion")):
            self.assertEqual(decode("fxa_selection_candidate", value, context)["label"], label)
        self.assertEqual(decode("fxa_selection_candidate", 79, context)["status"], "unverified")
        self.assertEqual(decode("fxa_basic_chorus_delay_mix_chorus", 335, context)["status"], "unverified")

    def test_android_asset_is_an_exact_copy_of_the_canonical_catalog(self):
        canonical = ROOT / "evidence/pc1x-program-common-fx-observed.json"
        android_asset = ROOT / "android/app/src/main/assets/pc1x-program-common-fx-observed.json"
        self.assertEqual(android_asset.read_bytes(), canonical.read_bytes())
