"""Research-only PC1X planner positive/negative test cases."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from plan_sound_recipe import plan, BriefError, load, MATRIX

def example(family="pad", kind="description_only"):
    return {"schema_version": "0.1", "target_instrument": "Kurzweil PC1X internal sound engine",
            "request_text": "Suono espressivo", "reference": {"kind": kind},
            "characteristics": {"family": family, "brightness": 2},
            "deliverable": {"format": "pc1x_sound_recipe", "installability": "research_only"}}

class PlannerTest(unittest.TestCase):
    def test_multiple_families_are_never_installable(self):
        for family in ("lead", "pad", "piano", "organ", "bass", "strings", "brass", "hybrid", "effects", "other", "unknown"):
            result = plan(example(family))
            self.assertEqual(result["parameter_edits"], [])
            self.assertFalse(result["sysex_generated"])
            self.assertFalse(result["midi_out_authorized"])
            self.assertFalse(result["hardware_audio_verified"])

    def test_artist_is_optional_and_not_hardcoded(self):
        x = example("lead", "artist_and_track")
        x["reference"].update({"artist": "Un artista qualunque", "track": "Un brano immaginario"})
        self.assertEqual(plan(x)["reference"]["track"], "Un brano immaginario")

    def test_claimed_audio_is_not_analyzed_by_this_program(self):
        x = example(kind="user_provided_local_audio")
        with self.assertRaises(BriefError):
            plan(x)
        x["reference"].update({"provenance": "local user file", "evidence": "local_audio_analyzed"})
        self.assertFalse(plan(x)["reference_audio_analyzed_by_planner"])

    def test_never_allow_device_claim_or_patch_field(self):
        x = example()
        x["deliverable"]["installability"] = "device_verified"
        with self.assertRaises(BriefError):
            plan(x)
        x = example()
        x["edits"] = [{"offset": 453, "value": 15}]
        with self.assertRaises(BriefError):
            plan(x)

    def test_invalid_target_and_unsupported_values(self):
        x = example()
        x["target_instrument"] = "External software synthesizer"
        with self.assertRaises(BriefError):
            plan(x)
        for bad in (-1, 6, 2.0, True):
            x = example()
            x["characteristics"]["brightness"] = bad
            with self.assertRaises(BriefError):
                plan(x)

    def test_unreviewed_allowlist_rejected(self):
        m = load(MATRIX)
        m["general_android_write_allowlist"] = ["unknown"]
        with self.assertRaises(BriefError):
            plan(example(), matrix=m)

if __name__ == "__main__":
    unittest.main()
