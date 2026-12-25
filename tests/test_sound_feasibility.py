import copy
import os
from pathlib import Path
import subprocess
import sys
import unittest

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from tools.assess_sound_feasibility import ATTACK, KEYMAP, SCHEMAS, assess
from tools.inspect_sound import FACTORY, FACTORY_101, FACTORY_101_SHA256, catalog_fields, extend_layer, layer_profile
from tools.pc1x_discovery.engine import strict_load
from tools.pc1x_discovery.frq_firmware_anchor import PC1_SHA
from tools.sound_inspection_extended import ALGORITHM, DSP1, DSP2
from tools.plan_sound_recipe import BriefError

LOCAL_SOLAR = (Path(os.environ["LOCALAPPDATA"]) / "Pc1xResearch/PC1X-161/Solar-Lead.json"
               if os.environ.get("LOCALAPPDATA") else None)


def profile(name):
    raw = {KEYMAP: 128}
    layer = layer_profile(name, 1, raw, FACTORY)
    extend_layer(layer, raw, catalog_fields(), "Kurzweil PC1X", "2.02", FACTORY)
    return {"schema_version": "pc1x-sound-inspection/2", "editing_authorized": False,
            "comparison": None, "program": {"program": name, "model": "Kurzweil PC1X", "os": "2.02",
                                           "format": FACTORY, "input_sha256": PC1_SHA,
                                           "provenance": ["Synthetic"], "layers": [layer]}}


class SoundFeasibilityTest(unittest.TestCase):
    def setUp(self):
        self.brief = strict_load(ROOT / "coordination/results/PC1X-149/brief.json")
        self.atlas = strict_load(SCHEMAS / "pc1x-layer-field-atlas-v0.14.json")
        self.validator = Draft202012Validator(strict_load(SCHEMAS / "pc1x-sound-inspection-v2.schema.json"))
        self.profiles = [profile("Solar Lead"), profile("Piano & Strings")]

    def assessment(self):
        return assess(self.brief, self.profiles, self.atlas, self.validator)

    def test_original_brief_separates_donor_values_and_blocks_all_intents(self):
        before = copy.deepcopy(self.profiles)
        out = self.assessment()
        self.assertEqual(self.profiles, before)
        self.assertEqual(out["status"], "NO_AUTHORIZED_OPERATIONS")
        self.assertEqual(len(out["proposal"]), 4)
        self.assertEqual(len(out["donor_observations"]), 2)
        self.assertTrue(all(not row["authorized"] and "observed_raw" not in row for row in out["proposal"]))
        by_id = {row["id"]: row for row in out["proposal"]}
        self.assertIn("PC2-only", by_id[ATTACK]["evidence"])
        self.assertEqual(by_id[ATTACK]["feasibility"]["semantics"], "unproven")
        self.assertIn("grants no editing permission", out["identity_scope"])
        self.assertTrue(all(row["status"] == "unknown" and not row["editing_authorized"]
                            for donor in out["donor_observations"] for row in donor["dsp_advisory"]))

    def test_published_dsp_advisory_in_donor_preview_is_consultive(self):
        self.brief["constraints"]["os_version"] = "1.01"
        for doc in self.profiles:
            program = doc["program"]
            program.update(format=FACTORY_101, os="1.01", input_sha256=FACTORY_101_SHA256)
            for layer in program["layers"]:
                for field in layer["fields"].values():
                    field["context"].update(format=FACTORY_101, os="1.01")
                for field_id, value in zip((ALGORITHM,DSP1,DSP2),(1,2,60)):
                    layer["fields"][field_id]["evidence_class"] = "raw"
                    layer["fields"][field_id]["raw"] = {
                        "status": "known", "value": value, "evidence": ["synthetic fixture"]
                    }
        before=copy.deepcopy(self.profiles)
        out=self.assessment()
        self.assertEqual(before,self.profiles)
        self.assertTrue(all(not row["authorized"] for row in out["proposal"]))
        for donor in out["donor_observations"]:
            advisory=donor["dsp_advisory"][0]
            self.assertEqual("observed",advisory["status"])
            self.assertEqual([25,99],advisory["joint_support_bounds"])
            self.assertEqual("unknown",advisory["compatibility"])
            self.assertFalse(advisory["editing_authorized"])

    def test_unknown_os_is_blocked(self):
        self.brief["constraints"]["os_version"] = "UNKNOWN"
        self.assertTrue(all(row["feasibility"]["os"] == "unverified" for row in self.assessment()["proposal"]))

    def test_os101_factory_identity_and_relabelled_profiles(self):
        self.brief["constraints"]["os_version"] = "1.01"
        for doc in self.profiles:
            p = doc["program"]
            p.update(format=FACTORY_101, os="1.01", input_sha256=FACTORY_101_SHA256)
            for layer in p["layers"]:
                for field in layer["fields"].values():
                    field["context"].update(format=FACTORY_101, os="1.01")
        result = self.assessment()
        self.assertTrue(all(not row["authorized"] for row in result["proposal"]))
        self.profiles[0]["program"]["input_sha256"] = "0" * 64
        with self.assertRaisesRegex(BriefError, "identity"):
            self.assessment()
        self.profiles[0]["program"]["input_sha256"] = FACTORY_101_SHA256
        self.profiles[0]["program"]["os"] = "2.02"
        with self.assertRaisesRegex(BriefError, "identity"):
            self.assessment()
        self.profiles[0]["program"].update(format=FACTORY, os="1.01")
        for layer in self.profiles[0]["program"]["layers"]:
            for field in layer["fields"].values():
                field["context"]["format"] = FACTORY
        with self.assertRaisesRegex(BriefError, "identity"):
            self.assessment()

    @unittest.skipUnless(LOCAL_SOLAR is not None and LOCAL_SOLAR.is_file(),
                         "local PC1X-161 Solar Lead OS 1.01 profile required")
    def test_real_os101_solar_rejects_os202_format_relabel(self):
        solar = strict_load(LOCAL_SOLAR)
        program = solar["program"]
        self.assertEqual((program["format"], program["os"], program["input_sha256"]),
                         (FACTORY_101, "1.01", FACTORY_101_SHA256))
        self.assertTrue(self.validator.is_valid(solar))
        self.assertTrue(all(prediction["status"] == "unknown"
                            for layer in program["layers"] for prediction in layer["predictions"].values()))
        program["format"] = FACTORY
        for layer in program["layers"]:
            for field in layer["fields"].values():
                field["context"]["format"] = FACTORY
        self.assertTrue(self.validator.is_valid(solar))
        with self.assertRaisesRegex(BriefError, "profile identity"):
            assess(self.brief, [solar, self.profiles[1]], self.atlas, self.validator)
        program.update(os="2.02", input_sha256=PC1_SHA)
        with self.assertRaisesRegex(BriefError, "field context identity"):
            assess(self.brief, [solar, self.profiles[1]], self.atlas, self.validator)

    def test_rejects_incompatible_brief_and_missing_atlas_field(self):
        self.brief["characteristics"]["family"] = "lead"
        with self.assertRaisesRegex(BriefError, "incompatible"):
            self.assessment()
        self.brief["characteristics"]["family"] = "pad"
        self.atlas["fields"] = [field for field in self.atlas["fields"] if field["id"] != ATTACK]
        with self.assertRaisesRegex(BriefError, "missing a required field"):
            self.assessment()

    def test_rejects_missing_field_and_wrong_donor_context(self):
        field = self.profiles[0]["program"]["layers"][0]["fields"].pop(KEYMAP)
        with self.assertRaisesRegex(BriefError, "valid standalone"):
            self.assessment()
        self.profiles[0]["program"]["layers"][0]["fields"][KEYMAP] = field
        field["context"]["os"] = "UNKNOWN"
        with self.assertRaisesRegex(BriefError, "field context identity"):
            self.assessment()

    def test_export_is_rejected_at_brief_and_cli_boundaries(self):
        self.brief["deliverable"]["installability"] = "device_verified"
        with self.assertRaisesRegex(BriefError, "No installed"):
            self.assessment()
        invoked = subprocess.run([sys.executable, str(ROOT / "tools/assess_sound_feasibility.py"),
                                  "brief.json", "a.json", "b.json", "--export"], capture_output=True, check=False)
        self.assertEqual(invoked.returncode, 2)
        self.assertEqual(invoked.stdout, b"")
